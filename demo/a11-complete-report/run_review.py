"""Upload this demo bundle to a running hw-review instance and print the result.

Usage:
    backend\\.venv\\Scripts\\python.exe demo\\a11-complete-report\\run_review.py [--base-url URL]

Requires a local session endpoint (loopback only) and a running server.
"""

from __future__ import annotations

import http.cookiejar
import json
import mimetypes
import os
import sys
import time
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "TCY30-DS-硬件测试报告-V1.0.xls"
EVIDENCE = sorted((ROOT / "evidence").glob("*.xls"))
MANIFEST = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
BASE = os.environ.get("HW_REVIEW_BASE_URL", "http://127.0.0.1:8766")


def opener():
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
    )


def call(op, method, path, body=None, headers=None, timeout=300):
    request = urllib.request.Request(BASE + path, data=body, method=method)
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    with op.open(request, timeout=timeout) as response:
        raw = response.read()
        return response.status, (json.loads(raw) if raw else None)


def multipart(fields, files):
    boundary = "----hwr" + uuid.uuid4().hex
    out = bytearray()
    for name, value in fields.items():
        out += (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n"
            f"{value}\r\n"
        ).encode("utf-8")
    for field, path in files:
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        out += (
            f"--{boundary}\r\n"
            f"Content-Disposition: form-data; name=\"{field}\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n"
        ).encode("utf-8")
        out += path.read_bytes()
        out += b"\r\n"
    out += f"--{boundary}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={boundary}"


def poll(op, task_id, timeout=1200):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        _, payload = call(op, "GET", f"/api/tasks/{task_id}")
        if payload["state"] != last:
            print("state:", payload["state"], flush=True)
            last = payload["state"]
        if payload["state"] in {"READY_FOR_REVIEW", "COMPLETED", "FAILED"}:
            return payload
        time.sleep(3)
    raise SystemExit("timeout waiting for task")


def main() -> None:
    global BASE
    if "--base-url" in sys.argv:
        BASE = sys.argv[sys.argv.index("--base-url") + 1]
    if len(EVIDENCE) != len(MANIFEST):
        raise SystemExit(f"manifest entries {len(MANIFEST)} != evidence files {len(EVIDENCE)}")

    op = opener()
    status, _ = call(
        op, "POST", "/api/session/local",
        body=json.dumps({"role": "combined"}).encode(),
        headers={"Content-Type": "application/json"},
    )
    if status != 200:
        raise SystemExit(f"local session failed: {status}")

    _, templates = call(op, "GET", "/api/templates")
    template_id = templates["templates"][0]["id"]

    files = [("supporting_files", path) for path in EVIDENCE]
    files.append(("primary_report", REPORT))
    body, ctype = multipart(
        {
            "template_id": template_id,
            "supporting_manifest": json.dumps(MANIFEST, ensure_ascii=False),
        },
        files,
    )
    status, payload = call(op, "POST", "/api/tasks", body=body, headers={"Content-Type": ctype})
    if status != 201:
        raise SystemExit(f"create failed: {status} {payload}")
    task_id = payload["id"]
    print("task:", task_id)
    call(op, "POST", f"/api/tasks/{task_id}/execute")

    detail = poll(op, task_id)
    counts: dict[str, int] = {}
    for result in detail["rule_results"]:
        counts[result["initial_status"]] = counts.get(result["initial_status"], 0) + 1
        print(
            result["rule_id"],
            result["initial_status"],
            result["basis_code"],
            "|",
            (result.get("basis_text") or "")[:80],
        )
    print("counts:", counts)


if __name__ == "__main__":
    main()
