"""Optional feedback on published examples; this is not the official grader."""

import argparse
import json
from pathlib import Path

import torch

from experiment_data import public_data
from runtime import assert_close, load_implementation


def run_checks(implementation):
    if isinstance(implementation, (str, Path)):
        implementation = load_implementation(implementation)
    rows = []
    for example in public_data()["examples"]:
        try:
            args = [value.clone() if isinstance(value, torch.Tensor) else value
                    for value in example["args"]]
            with torch.no_grad():
                actual = getattr(implementation, example["function"])(*args, **example["kwargs"])
            expected = example["expected"]
            assert_close(actual, expected)
            error = float((actual.float() - expected.float()).abs().max())
            rows.append(dict(id=example["id"], title=example["title"], passed=True,
                             max_abs_error=error, message=f"Passed; maximum error {error:.3g}"))
        except Exception as exc:
            rows.append(dict(id=example["id"], title=example["title"], passed=False,
                             message=f"{type(exc).__name__}: {exc}"))
    return dict(items=rows, passed=sum(row["passed"] for row in rows), checked=len(rows),
                note="Published examples only. Teaching staff use separate inputs for official grading.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--implementation", default="student.py")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    try:
        result = run_checks(args.implementation)
    except Exception as exc:
        result = dict(items=[], passed=0, checked=0, load_error=f"{type(exc).__name__}: {exc}")
    for row in result["items"]:
        print(f"{row['id']}: {row['message']}")
    print(result.get("load_error", f"Published examples passed: {result['passed']}/{result['checked']}. No official score."))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
