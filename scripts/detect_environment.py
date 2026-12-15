#!/usr/bin/env python3
"""
Environment detector for the local-only-data-storage skill.

Condition A (Browser/Web): no direct local filesystem access -> HALT.
Condition B (Desktop + local access): MCP Filesystem / Computer Use available -> proceed.

This script is a reference helper. In Claude Desktop, the model should perform
the same checks using its available tools (list MCP filesystem tools, probe the
user-approved directory) before handling any user data.

Usage:
    python3 scripts/detect_environment.py [--probe-dir PATH]

Exit codes:
    0 -> Condition B (local access detected)
    2 -> Condition A (web/browser, halt)
"""

import argparse
import os
import sys

REQUIRED_AR_MESSAGE = (
    "لضمان عدم حفظ بياناتك سحابياً وحفظها مباشرة داخل مجلدات جهازك، "
    "هذه الميزة تتطلب استخدام تطبيق سطح المكتب (Claude Desktop) مع تفعيل "
    "صلاحية الوصول للمجلدات المحلية. يرجى تحميل التطبيق وتثبيته لتشغيل هذه الميزة."
)

# Env vars commonly set by hosted/web runtimes (heuristic only).
WEB_RUNTIME_HINTS = (
    "SANDBOX",
    "E2B",
    "VERCEL",
    "NETLIFY",
    "CLOUD_RUN",
    "COLAB",
    "REPL_ID",
)


def looks_like_web_runtime() -> bool:
    return any(os.environ.get(k) for k in WEB_RUNTIME_HINTS)


def probe_local_dir(path: str) -> bool:
    """Return True if path exists, is a dir, and is writable (local probe)."""
    if not path:
        return False
    try:
        return os.path.isdir(path) and os.access(path, os.W_OK)
    except OSError:
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect Condition A vs B.")
    parser.add_argument(
        "--probe-dir",
        default=os.environ.get("CLAUDE_LOCAL_DATA_DIR", ""),
        help="User-approved local directory to probe (e.g. ~/Documents/Claude_Data).",
    )
    args = parser.parse_args()

    probe = os.path.expanduser(args.probe_dir) if args.probe_dir else ""
    local_ok = probe_local_dir(probe)

    if local_ok and not looks_like_web_runtime():
        print("Condition B: Desktop App with Local Access — proceed to Local Storage Protocol.")
        print(f"Probe OK: {probe}")
        return 0

    print("Condition A: Browser / Web Interface — HALT immediately.")
    print(REQUIRED_AR_MESSAGE)
    if looks_like_web_runtime():
        print("(Heuristic: hosted/web runtime env detected.)", file=sys.stderr)
    if probe and not local_ok:
        print(f"(Probe failed for: {probe})", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
