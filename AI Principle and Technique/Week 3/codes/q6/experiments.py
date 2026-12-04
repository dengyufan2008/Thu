"""Stage-by-stage long-sequence correctness and information-access experiments."""

import argparse
import json
from pathlib import Path

import torch

from experiment_data import DEFAULT_WINDOW, LONG_LENGTHS, data_seed, make_long_inputs, expected_output
from runtime import assert_close, load_implementation


def max_abs_difference(left, right):
    return float((left - right).abs().max())


def output_summary(output):
    """Show a few query outputs without dumping a quadratic attention matrix."""
    length = output.shape[1]
    return [dict(query_index=index, first_four_values=output[0, index, :4].tolist(),
                 l2_norm=float(output[0, index].norm()))
            for index in (0, length // 2, length - 1)]


def run_experiments(module, part="all", quick=False):
    """Run only the requested stage, so Q6.1 can be checked before later TODOs."""
    if part not in ("full", "causal", "window", "all"):
        raise ValueError("part must be full, causal, window, or all")
    torch.set_num_threads(1)
    rows = []
    with torch.no_grad():
        for length in ((64, 129) if quick else LONG_LENGTHS):
            Q, K, V = make_long_inputs(length)
            row = dict(length=length, data_seed=data_seed(length))
            if part in ("full", "all"):
                output = module.attention(Q, K, V, causal=False)
                expected = expected_output(length, "full")
                assert_close(output, expected)
                row["full"] = dict(output_shape=list(output.shape),
                                   max_abs_error=max_abs_difference(output, expected),
                                   query_output_summary=output_summary(output))
            if part in ("causal", "all"):
                output = module.attention(Q, K, V, causal=True)
                expected = expected_output(length, "causal")
                assert_close(output, expected)
                cut = length // 2
                altered_k, altered_v = K.clone(), V.clone()
                altered_k[:, cut:] += 10
                altered_v[:, cut:] -= 10
                changed = module.attention(Q, altered_k, altered_v, causal=True)
                assert_close(output[:, :cut], changed[:, :cut])
                row["causal"] = dict(
                    output_shape=list(output.shape),
                    max_abs_error=max_abs_difference(output, expected),
                    query_output_summary=output_summary(output),
                    future_perturbation=dict(
                        changed_key_start=cut, unchanged_query_end_exclusive=cut,
                        key_delta=10, value_delta=-10,
                        earlier_output_max_abs_change=max_abs_difference(
                            output[:, :cut], changed[:, :cut])))
            if part in ("window", "all"):
                window = DEFAULT_WINDOW
                output = module.sliding_window_attention(Q, K, V, window)
                expected = expected_output(length, "window", window)
                assert_close(output, expected)
                query = length // 2
                first_visible = max(0, query - window + 1)
                altered_k, altered_v = K.clone(), V.clone()
                altered_k[:, :first_visible] += 10
                altered_v[:, :first_visible] -= 10
                altered_k[:, query + 1:] -= 10
                altered_v[:, query + 1:] += 10
                changed = module.sliding_window_attention(Q, altered_k, altered_v, window)
                assert_close(output[:, query], changed[:, query])

                # Optional diagnostic: the oldest record is visible to full causal attention only.
                remote_v = V.clone()
                remote_v[:, 0, :] += 10
                causal_output = module.attention(Q, K, V, causal=True)
                causal_expected = expected_output(length, "causal")
                assert_close(causal_output, causal_expected)
                causal_changed = module.attention(Q, K, remote_v, causal=True)
                local_changed = module.sliding_window_attention(Q, K, remote_v, window)
                causal_change = max_abs_difference(causal_output[:, -1], causal_changed[:, -1])
                assert causal_change > 1e-6, "The remote Value must affect full causal attention"
                assert_close(output[:, -1], local_changed[:, -1])
                row["window"] = dict(
                    output_shape=list(output.shape),
                    window_size=window,
                    max_abs_error=max_abs_difference(output, expected),
                    query_output_summary=output_summary(output),
                    inaccessible_key_perturbation=dict(
                        query_index=query, first_visible_key=first_visible,
                        last_visible_key=query,
                        selected_output_max_abs_change=max_abs_difference(
                            output[:, query], changed[:, query])),
                    remote_value_probe=dict(
                        query_index=length - 1, changed_key_index=0, value_delta=10,
                        full_causal_output_max_abs_change=causal_change,
                        window_output_max_abs_change=max_abs_difference(
                            output[:, -1], local_changed[:, -1])))
            rows.append(row)
            modes = ", ".join(mode for mode in ("full", "causal", "window") if mode in row)
            print(f"T={length:4d}, seed={row['data_seed']}: {modes} checks passed")
    return dict(part=part, quick=quick, passed=True, device="cpu", dtype="float32",
                batch=1, key_dim=32, value_dim=32, threads=1, grad_enabled=False,
                data_note="Q, K, V depend only on sequence length and are shared with benchmark.py",
                summary_note="Zero-based query indices; only the first four output components are shown",
                rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=("full", "causal", "window", "all"), default="all")
    parser.add_argument("--implementation", default="student.py")
    parser.add_argument("--output", type=Path, default=Path("checks.json"))
    parser.add_argument("--quick", action="store_true", help="Use T=64 and T=129 for a smoke test")
    args = parser.parse_args()
    try:
        result = run_experiments(load_implementation(args.implementation), args.part, args.quick)
    except Exception as exc:
        parser.exit(1, f"Experiment stopped: {type(exc).__name__}: {exc}\n"
                       "No successful experiment report was written.\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
