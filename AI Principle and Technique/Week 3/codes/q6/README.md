# Q6 · Implementing Efficient Attention

Complete the seven TODOs in `student.py`. All required experiments use CPU;
no training, dataset download, GPU, or frontend installation is needed.

## Setup and launch

Use Python 3.10–3.12 with PyTorch 2.6.0. From this directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt --index-url https://download.pytorch.org/whl/cpu
python server.py --port 8776
```

On Windows activate `.venv\Scripts\activate`. On macOS omit the index URL.
An existing environment with PyTorch 2.6.0 can be used directly. Open
http://127.0.0.1:8776; select another port if necessary. The app runs locally
without an account or a connection to the teacher's computer.

## Complete only the TODOs

| Question | TODOs | Task |
|---|---|---|
| Q6.1 | 1, unmasked branch of 2, 3 | Scaled dot products, weights, weighted values |
| Q6.2 | 4, masked branch of 2 | Causal mask and masked normalization |
| Q6.3 | 5, 6, 7 | Window mask and local computation |

Keep the supplied assembly, indexing, tracing, and optional `block_size`
argument unchanged. Basic operations such as `matmul`, `einsum`, `softmax`,
slicing, and broadcasting are allowed. Do not call ready-made attention APIs
or use saved expected outputs in place of your implementation.

Q/K have shape `[B,T,d_k]`; V and the output have shape `[B,T,d_v]`.
The mask uses True for allowed positions. The causal window includes the
current token: `max(0, i-w+1) <= j <= i`. The default block schedule must avoid
a global `T x T` score matrix. The timer alone requests `block_size=T` to
measure the dense-window baseline using the same code.

## Browser: saved examples and your live code

**Demo · Example results** lets you explore saved examples before completing
the exercise. Choose 16 or 32 repeated
keys, or three records; compare Full, Causal, and Sliding window. Preset
windows and original/changed-Value comparisons are available. Click any query
or switch Q/K/V, Scores, Mask, Weights, and Output views. Arbitrary input edits
and random seeds are available in Student mode, not Demo.

**Student · My implementation** reloads your `student.py` on each run. Use
the controls to adjust sequence length, window, random seed, and Values
for the record/repeated-key cases. Save your code and rerun or enable automatic
refresh. Complete Q6.1 to run Full, then Q6.2 to run Causal, then Q6.3 to run
Sliding window. You can test each stage as you complete it. If a run fails,
use the error message to locate the TODO to complete or correct.
Uncomputed local scores appear as a dash. Contribution rows use the recorded
weights and input Values; the output is what your function actually returned.

The browser uses at most 32 positions. These examples do not replace the
required long-sequence experiments. The three-record case is optional.

## Public self-checks and official grading

```bash
python self_check.py --json self_check.json
```

The browser's **Run optional self-checks** button runs the same checks on your
code, including while Demo is selected. Results show passed/failed examples
and numerical errors, not an official score. Running this command or submitting
its results earns no points.

`data/public_cases.pt` contains published input tensors and expected outputs;
`data/demo_cases.json` contains saved visualization data. Public examples
support debugging; they
do not establish correctness on every input. Do not change these helpers/data.

Teaching staff rerun your submitted `student.py` with separate inputs. Q6.1
is worth 4 automatic points, Q6.2 is worth 4, and Q6.3 is worth 4. The criteria
cover component correctness, batches, rectangular blocks, unequal key/value
dimensions, causality, window boundaries, and actual local computation.
Implementation points do not depend on your machine's speed. Q6.4 has
another 4 report points requiring human review, for 16 Q6 points total.

## Shared long-sequence experiments

All methods use the same published CPU float32 Q/K/V at each length:
`B=1`, `d_k=d_v=32`, `T=256,512,1024,2048`. These tensors were generated with
seed `113 + T` and saved together with independent expected outputs. Input
copies keep perturbations from changing later experiments.

```bash
python experiments.py --part full --output full_checks.json
python experiments.py --part causal --output causal_checks.json
python experiments.py --part window --output window_checks.json
python experiments.py --part all --output checks.json
python benchmark.py --output benchmark.json
```

Run each stage as you complete it; submit the final `checks.json` and
`benchmark.json`. `--quick` is for debugging and does not replace the full run.
The experiment checks outputs against saved expected tensors, alters future
K/V to test causality, and alters inaccessible keys and the first Value to
investigate information range. The distant-Value probe is optional diagnostic
output and needs no report analysis. Report numerical errors and selected
output summaries, not entire long attention matrices.

The benchmark has seven configurations: vary T over the four lengths with
w=32; vary w=16,32,64,128 at T=1024, counting the shared configuration once.
All four modes execute your code:

| Mode | Computation |
|---|---|
| full | `attention(..., causal=False)` |
| causal | `attention(..., causal=True)` |
| dense_window | `sliding_window_attention(..., block_size=T)` |
| compact_window | `sliding_window_attention(...)`, default compact blocks |

The dense-window schedule forms one full score matrix before applying the
same window mask. The compact schedule processes local blocks. Each is checked
against the supplied expected outputs before timing. The main speedup is
`dense_window / compact_window`, which compares the same visibility pattern.
Full and causal outputs need not equal windowed outputs.

Timings use CPU float32, one thread, and no gradients. After warm-up, the modes
of a configuration are timed in five interleaved rounds with a rotating order,
so a temporarily busy machine does not slow only one mode. `latencies_ms` is
the median over the rounds, and `latency_ranges_ms` gives the fastest and
slowest round. Timings include mask construction and exclude data loading,
checks, operation counting, tracing, and printing. Full/causal timings can be
reused at the same T. For every mode, `observed_matmul_macs` records the
executed matrix-multiplication work outside the timed region; unlike latency,
it does not depend on the machine. Counts of allowed pairs and supplied-schedule
scores are also included; none of these are peak-memory measurements. There is
no minimum speedup.

## Q6.4: analyze the measured runtime (4 points)

Use the measurements in `benchmark.json`, not a target speedup. Include the seven-configuration table with four median latencies and `dense_window / compact_window`, and cite the machine/timing information saved by the script. The four points assess explanations:

1. **Dense masking (1 point).** Compare full and dense causal attention at `T=256` and `T=2048`. Explain why masking future keys does not necessarily accelerate a dense matrix multiplication. Explain whether a narrow dense-window mask avoids computing the full score matrix, and relate this to the measured latencies and the recorded `observed_matmul_macs`.
2. **Sequence length (2 points).** At `w=32`, explain how the dense-window/compact-window speedup changes with `T`, using at least two configurations. Explain how local blocks can be slower on short inputs. Distinguish this equal-output comparison from full causal versus a shorter window, which changes the available information. This part allocates 1 point to the measured length-dependent speedup and 1 point to the explanation of short-sequence overhead and the same-pattern comparison.
3. **Window size (1 point).** At `T=1024`, compare compact-window timings for `w=16,32,64,128`, using at least two configurations. Discuss scores per block versus the number of block calls. Explain the trend or exceptions you observe; a smaller window need not always be faster.

Points are awarded for the required explanations supported by your measurements.

## Report and submission

Submit `student.py`, the combined full-length `checks.json`, and the full `benchmark.json`. Add the following to the PDF report for the homework:

- Long-sequence correctness evidence for standard, causal, and windowed attention, using output summaries rather than full attention matrices.
- The future-information experiment: modify the second half of K/V and compare causal outputs in the first half.
- CPU/PyTorch information, all four per-mode errors and latencies, and the dense-window/compact-window speedup for the seven configurations.
- Runtime explanations covering dense masks, sequence length, window size, and overhead on short sequences.

| Report item | Points | Criteria |
|---|---:|---|
| Q6.4 | 4 | Measured dense-mask comparison: 1; measured length-dependent speedup: 1; short-sequence overhead and same-pattern comparison: 1; window-size/block-call tradeoff: 1 |



