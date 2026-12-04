"""Serve the local Attention Lab and run the current student implementation.

Only the three web assets are served. Student Python stays on the local machine
and is reloaded on every run; no notebook kernel or external service is needed.
"""

import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
from types import ModuleType
from urllib.parse import urlparse

import torch

from cases import make_case
from copy import deepcopy
from functools import lru_cache

from self_check import run_checks


ROOT = Path(__file__).resolve().parent
RUN_LOCK = threading.RLock()


def load_source(path):
    """Reload saved source, including rapid edits, without a bytecode cache."""
    path = Path(path).resolve()
    module = ModuleType("attention_lab_submission")
    module.__file__ = str(path)
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), module.__dict__)
    return module


def matrix_json(tensor):
    """Represent uncomputed or masked cells as JSON null."""
    return [[float(x) if torch.isfinite(x) else None for x in row]
            for row in tensor.detach().cpu()]


@lru_cache(maxsize=1)
def demo_data():
    return json.loads((ROOT / "data/demo_cases.json").read_text(encoding="utf-8"))


def inspect_demo(payload):
    preset = payload.get("demo_preset", "sequence16")
    variant = payload.get("demo_variant", "base")
    mode = payload.get("mode", "causal")
    window = int(payload.get("window", 4)) if mode == "window" else 0
    try:
        result = deepcopy(demo_data()["results"][f"{preset}:{variant}:{mode}:{window}"])
    except KeyError:
        raise ValueError("Choose an available Demo preset, variant, and window") from None
    selected = min(max(0, int(payload.get("selected_query", 0))), len(result["labels"]) - 1)
    result.update(selected_query=selected, row_sum=sum(result["weights"][selected]))
    result.pop("contributions", None)
    return result


def inspect_attention(payload, implementation_path):
    """Convert the executed implementation's trace into the visualized stages."""
    implementation = payload.get("implementation", "demo")
    if implementation == "demo":
        return inspect_demo(payload)
    if implementation != "student":
        raise ValueError("implementation must be demo or student")
    mode = payload.get("mode", "causal")
    if mode not in ("full", "causal", "window"):
        raise ValueError("mode must be full, causal, or window")
    window = int(payload.get("window", 2))
    if not 1 <= window <= 32:
        raise ValueError("window must be between 1 and 32")
    case_name = payload.get("case", "sequence")
    case = make_case(case_name, int(payload.get("length", 16)),
                     int(payload.get("seed", 7)))
    Q, K, V = case["Q"], case["K"], case["V"].clone()
    length = Q.shape[1]
    selected = int(payload.get("selected_query", 0))
    if not 0 <= selected < length:
        raise ValueError("selected_query is outside the sequence")
    for key, values in payload.get("value_overrides", {}).items():
        index = int(key)
        if not 0 <= index < length:
            raise ValueError("value override index is outside the sequence")
        values = values if isinstance(values, list) else [values]
        replacement = torch.tensor(values, dtype=V.dtype)
        if replacement.shape != V[0, index].shape or not torch.isfinite(replacement).all():
            raise ValueError("each Value override must contain d_v finite numbers")
        V[0, index] = replacement

    with RUN_LOCK, torch.inference_mode():
        module = load_source(implementation_path)
        trace = []
        if mode == "window":
            output = module.sliding_window_attention(Q, K, V, window, trace=trace)
        else:
            output = module.attention(Q, K, V, causal=mode == "causal", trace=trace)
        if not isinstance(output, torch.Tensor) or output.shape != V.shape:
            raise ValueError(f"output must have shape {tuple(V.shape)}")
        if not torch.isfinite(output).all():
            raise ValueError("output contains NaN or infinity; inspect masking and softmax")
        if not trace:
            raise ValueError("No trace was recorded. Keep the supplied tracing scaffold.")

        scores = torch.full((length, length), float("nan"))
        weights = torch.zeros(length, length)
        allowed = torch.zeros(length, length, dtype=torch.bool)
        computed = torch.zeros_like(allowed)
        block_info = []
        for block in trace:
            block_scores = block["scores"][0].detach().cpu()
            block_weights = block["weights"][0].detach().cpu()
            rows, cols = block_scores.shape
            q0, k0 = int(block["q_start"]), int(block["k_start"])
            region = (slice(q0, q0 + rows), slice(k0, k0 + cols))
            scores[region] = block_scores
            weights[region] = block_weights
            mask = block["allowed_mask"]
            if mask is None:
                mask = torch.ones_like(block_scores, dtype=torch.bool)
            elif mask.ndim == 3:
                mask = mask[0]
            allowed[region] = mask.detach().cpu()
            computed[region] = True
            block_info.append(dict(query_start=q0, query_end=q0 + rows,
                                   key_start=k0, key_end=k0 + cols,
                                   score_elements=rows * cols))
        if not torch.isfinite(weights).all():
            raise ValueError("attention weights contain NaN or infinity")
        # Display recorded values without recomputing an attention result.
        score_values = matrix_json(scores)
        mask_values = allowed.tolist()
        masked_values = [[value if keep else None for value, keep in zip(row, mask_row)]
                         for row, mask_row in zip(score_values, mask_values)]
        return dict(
            ok=True, implementation=implementation, mode=mode, case=case_name,
            labels=case["labels"], q=matrix_json(Q[0]), k=matrix_json(K[0]),
            v=matrix_json(V[0]), scores=score_values,
            masked_scores=masked_values, allowed=mask_values,
            computed=computed.tolist(), weights=matrix_json(weights),
            output=matrix_json(output[0]), selected_query=selected,
            row_sum=float(weights[selected].sum()), window=window,
            diagnostics=dict(computed_score_elements=sum(b["score_elements"] for b in block_info),
                             dense_score_elements=length * length,
                             blocks=block_info),
            file_status=dict(name=Path(implementation_path).name,
                             loaded_at=datetime.now(timezone.utc).isoformat(timespec="milliseconds")),
        )


def make_handler(implementation_path):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self, data, status=200):
            raw = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            route = urlparse(self.path).path
            if route == "/api/config":
                self.send_json(dict(
                    case_names=[dict(id="sequence", label="Repeated keys: long sequence"),
                                dict(id="records", label="Three records"), dict(id="random", label="Random sequence")],
                    implementation_names=[dict(id="demo", label="Demo - Example results"),
                                          dict(id="student", label="Student - My implementation")],
                    student_file=Path(implementation_path).name,
                    demo_presets=demo_data()["presets"],
                ))
                return
            assets = {"/": ("index.html", "text/html"),
                      "/index.html": ("index.html", "text/html"),
                      "/app.js": ("app.js", "text/javascript"),
                      "/styles.css": ("styles.css", "text/css")}
            if route == "/favicon.ico":
                self.send_response(204)
                self.end_headers()
                return
            if route not in assets:
                self.send_error(404)
                return
            name, content_type = assets[route]
            raw = (ROOT / "web" / name).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_POST(self):
            route = urlparse(self.path).path
            if route not in ("/api/attention", "/api/self-check"):
                self.send_error(404)
                return
            try:
                payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
                if route == "/api/attention":
                    result = inspect_attention(payload, implementation_path)
                else:
                    with RUN_LOCK:
                        result = run_checks(implementation_path)
                    result["ok"] = True
                self.send_json(result)
            except Exception as exc:
                self.send_json(dict(ok=False, implementation=payload.get("implementation", "student")
                                    if "payload" in locals() and isinstance(payload, dict) else "student",
                                    error=dict(type=type(exc).__name__, message=str(exc))))

        def log_message(self, format, *args):
            # Keep automatic refresh from flooding the terminal.
            if args and str(args[1] if len(args) > 1 else "").startswith("4"):
                super().log_message(format, *args)

    return Handler


def main():
    parser = argparse.ArgumentParser(description="Run the localhost Attention Lab.")
    parser.add_argument("--port", type=int, default=8776)
    parser.add_argument("--implementation", type=Path, default=ROOT / "student.py",
                        help="Path to the Python file to inspect (default: student.py).")
    args = parser.parse_args()
    torch.set_num_threads(1)
    implementation = args.implementation.resolve()
    if not implementation.is_file():
        parser.error(f"Implementation file does not exist: {implementation}")
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(implementation))
    except OSError as exc:
        parser.exit(1, f"Cannot listen on port {args.port}: {exc}. Use --port with an available port.\n")
    print(f"Attention Lab: http://127.0.0.1:{args.port}", flush=True)
    print(f"Student implementation: {implementation}", flush=True)
    print("Save the Python file, then rerun or enable auto-refresh. Press Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
