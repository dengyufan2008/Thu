# Deep Learning homework code

Use `q5/` for the MNIST experiments and `q6/` for Efficient Attention.

## Q5 · MNIST experiments

Write your Q5 code in `q5/`. Fill in the source paths and run commands in this
table to match your submission. Give commands relative to the `codes/` directory.

| Question | Source files | Run command |
| --- | --- | --- |
| Q5.2 · Feed-forward baseline | q5/Q23.py | cd q5 && python -u "Q23.py" |
| Q5.3 · Modified loss and search over `b` | q5/Q23.py | cd q5 && python -u "Q23.py" |
| Q5.5 · CNN comparison | q5/Q5.py | cd q5 && python -u "Q5.py" |

## Q6 · Efficient Attention

Complete the seven TODOs in `q6/student.py` and follow [the Q6 instructions](q6/README.md)
for setup. Run the commands below to generate the two required JSON files in
`q6/`.

```bash
cd q6
python experiments.py --part all --output checks.json
python benchmark.py --output benchmark.json
```

## Submission

Place `report_<student_id>.pdf` and the completed `codes/` directory at the top
level of `{student_id}_{student_name}.zip`. Upload that ZIP to Web Learner. Include the required
results, analysis, and written answers in the PDF report.
