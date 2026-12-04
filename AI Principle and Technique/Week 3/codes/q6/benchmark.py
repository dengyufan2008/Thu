"""CPU forward timings for four attention modes on shared long sequences."""

import argparse
import json
import platform
import statistics
from pathlib import Path

import torch
from torch.utils.benchmark import Timer

from experiment_data import (DEFAULT_WINDOW, LONG_LENGTHS, WINDOW_SIZES,
                             data_seed, make_long_inputs, expected_output)
from runtime import MatmulWork, assert_close, load_implementation


def cpu_name():
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


MODES = ("full", "causal", "dense_window", "compact_window")
ROUNDS = 5


def run_benchmark(module, quick=False):
    """Inputs are prebuilt; each timed call includes its own mask preparation."""
    torch.set_num_threads(1)
    configurations = [(t, DEFAULT_WINDOW) for t in LONG_LENGTHS]
    configurations += [(1024, w) for w in WINDOW_SIZES if w != DEFAULT_WINDOW]
    if quick:
        configurations = [(64, 16), (129, 32), (129, 16)]
    rows = []
    input_cache = {}
    global_mode_cache = {}

    def prepare(function, expected, length):
        """Check correctness, warm up, and count executed work outside the timed region."""
        actual = function()
        assert_close(actual, expected)
        for _ in range(3):
            function()
        with MatmulWork(length) as work:
            function()
        return dict(error=float((actual - expected).abs().max()),
                    macs=work.matmul_macs, global_scores=work.global_score_matrix)

    def measure(functions):
        """Interleave modes with a rotating order, so a busy period slows every mode."""
        modes = list(functions)
        samples = {mode: [] for mode in modes}
        for index in range(ROUNDS):
            for mode in modes[index % len(modes):] + modes[:index % len(modes)]:
                measurement = Timer("function()", globals={"function": functions[mode]},
                                    num_threads=1).blocked_autorange(
                                        min_run_time=0.02 if quick else 0.05)
                samples[mode].append(measurement.median * 1000)
        return {mode: dict(latency=statistics.median(values), range=[min(values), max(values)])
                for mode, values in samples.items()}

    with torch.no_grad():
        for length, window in configurations:
            if length not in input_cache:
                input_cache[length] = make_long_inputs(length)
            Q, K, V = input_cache[length]
            functions = dict(
                full=lambda: module.attention(Q, K, V, causal=False),
                causal=lambda: module.attention(Q, K, V, causal=True),
                dense_window=lambda: module.sliding_window_attention(Q, K, V, window, block_size=length),
                compact_window=lambda: module.sliding_window_attention(Q, K, V, window))
            expected = dict(full=expected_output(length, "full"),
                            causal=expected_output(length, "causal"),
                            dense_window=expected_output(length, "window", window),
                            compact_window=expected_output(length, "window", window))
            # Full and causal do not depend on the window; time them once per length.
            timed = MODES if length not in global_mode_cache else MODES[2:]
            results = {mode: prepare(functions[mode], expected[mode], length) for mode in timed}
            for mode, timing in measure({mode: functions[mode] for mode in timed}).items():
                results[mode].update(timing)
            if length not in global_mode_cache:
                global_mode_cache[length] = {mode: results[mode] for mode in MODES[:2]}
            results = {**global_mode_cache[length], **results}
            latencies = {mode: results[mode]["latency"] for mode in MODES}
            errors = {mode: results[mode]["error"] for mode in MODES}
            # This is the provided block schedule, not a measurement of arbitrary code.
            scheduled_pairs = sum(
                (min(start + window, length) - start)
                * (min(start + window, length) - max(0, start - window + 1))
                for start in range(0, length, min(window, length)))
            allowed_pairs = sum(min(i + 1, window) for i in range(length))
            row = dict(length=length, window=window, batch=1, key_dim=32, value_dim=32,
                       data_seed=data_seed(length), latencies_ms=latencies,
                       latency_ranges_ms={mode: results[mode]["range"] for mode in MODES},
                       max_abs_errors=errors,
                       same_pattern_speedup=latencies["dense_window"] / latencies["compact_window"],
                       dense_score_elements=length * length,
                       allowed_pairs=allowed_pairs, supplied_schedule_score_elements=scheduled_pairs,
                       observed_matmul_macs={mode: results[mode]["macs"] for mode in MODES},
                       global_score_matrix_observed={mode: results[mode]["global_scores"] for mode in MODES})
            rows.append(row)
            times = ", ".join(f"{mode}={value:.4f} ms" for mode, value in latencies.items())
            print(f"T={length:4d}, w={window:3d}: {times}, "
                  f"same-pattern speedup={row['same_pattern_speedup']:.2f}x, "
                  f"max_error={max(errors.values()):.3g}")
    return dict(cpu=cpu_name(), pytorch=torch.__version__, device="cpu", dtype="float32",
                threads=1, grad_enabled=False, quick=quick, includes_mask_construction=True,
                rounds=ROUNDS,
                timing_method="After warm-up, the modes of a configuration are timed in interleaved rounds with a rotating order; latencies_ms is the median over rounds and latency_ranges_ms gives the fastest and slowest round",
                timed_scope="Attention forward including mask construction; no input generation, correctness checks, operation counting, tracing, or printing",
                comparison="Full and causal timings describe different visibility patterns; dense_window / compact_window compares the same student code with full-length versus compact query blocks",
                data_note="Q, K, V depend only on sequence length, not on attention mode or window; shared with experiments.py",
                timing_reuse_note="Full and causal are measured once per sequence length and reused in rows with another window size",
                validation_note="Each mode is checked against published expected outputs generated by an independent oracle",
                score_count_note="allowed_pairs is semantic sparsity; supplied_schedule_score_elements is the supplied block schedule; observed_matmul_macs and global_score_matrix_observed are measured for every mode outside the timed region and do not depend on the machine",
                rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--implementation", default="student.py")
    parser.add_argument("--output", type=Path, default=Path("benchmark.json"))
    parser.add_argument("--quick", action="store_true", help="Three small configurations for a smoke test")
    args = parser.parse_args()
    try:
        result = run_benchmark(load_implementation(args.implementation), args.quick)
    except Exception as exc:
        parser.exit(1, f"Benchmark stopped: {type(exc).__name__}: {exc}\n"
                       "Complete and validate the implementation before measuring speed.\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
