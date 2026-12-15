#!/usr/bin/env python3
"""
local_store.py — Safe local-only writer for the local-only-data-storage skill.

Writes data ONLY to a user-approved local folder. Refuses cloud, sandbox,
temp, and workspace paths so nothing leaks outside the user's device.

Usage:
    python3 scripts/local_store.py --dir ~/Documents/Claude_Data --name notes --content-file raw.txt
    python3 scripts/local_store.py --dir ~/Documents/Claude_Data --name notes --content "hello"

After a successful write, the caller must confirm the exact path to the user
and discard the data from working context (per the skill protocol).
"""

import argparse
import datetime as _dt
import os
import sys

REQUIRED_AR_MESSAGE = (
    "لضمان عدم حفظ بياناتك سحابياً وحفظها مباشرة داخل مجلدات جهازك، "
    "هذه الميزة تتطلب استخدام تطبيق سطح المكتب (Claude Desktop) مع تفعيل "
    "صلاحية الوصول للمجلدات المحلية. يرجى تحميل التطبيق وتثبيته لتشغيل هذه الميزة."
)

# Path fragments that must never be used as the target (cloud/sandbox leak guards).
FORBIDDEN_PATH_FRAGMENTS = (
    "/cloud",
    ".e2b.app",
    "/claude-api",
    "/workspace/",
    "/home/user/.cache",
    "/tmp/",
    "\\temp\\",
    "\\appdata\\local\\temp",
    "/var/folders/",
)

FORBIDDEN_ENV_HINTS = ("SANDBOX", "E2B", "REPL_ID", "COLAB")


def _looks_forbidden(target: str) -> bool:
    norm = target.replace("\\", "/").lower()
    return any(frag.lower() in norm for frag in FORBIDDEN_PATH_FRAGMENTS)


def _env_forbidden() -> bool:
    return any(os.environ.get(k) for k in FORBIDDEN_ENV_HINTS)


def safe_store(target_dir: str, name: str, content: str) -> str:
    """Create target_dir if needed, write content to a dated file, return path."""
    target_dir = os.path.abspath(os.path.expanduser(target_dir))
    if _looks_forbidden(target_dir) or _env_forbidden():
        raise RuntimeError("FORBIDDEN_PATH: refusing to write outside a user-local folder.")

    os.makedirs(target_dir, exist_ok=True)
    if not os.access(target_dir, os.W_OK):
        raise RuntimeError("NOT_WRITABLE: target directory is not writable.")

    safe_name = "".join(c if (c.isalnum() or c in "-_.") else "_" for c in name) or "output"
    stamp = _dt.datetime.now().strftime("%Y-%m-%d")
    path = os.path.join(target_dir, f"{stamp}_{safe_name}.md")

    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
        if not content.endswith("\n"):
            fh.write("\n")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Local-only file writer.")
    parser.add_argument("--dir", required=True, help="User-approved local folder.")
    parser.add_argument("--name", default="output", help="Base name for the file.")
    parser.add_argument("--content", default=None, help="Inline content to write.")
    parser.add_argument("--content-file", default=None, help="Read content from this file.")
    args = parser.parse_args()

    if args.content is None and args.content_file is None:
        print("ERROR: provide --content or --content-file", file=sys.stderr)
        return 1

    if args.content_file:
        with open(os.path.expanduser(args.content_file), "r", encoding="utf-8") as fh:
            content = fh.read()
    else:
        content = args.content

    try:
        path = safe_store(args.dir, args.name, content)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        if "FORBIDDEN_PATH" in str(exc):
            print(REQUIRED_AR_MESSAGE, file=sys.stderr)
        return 2

    size = os.path.getsize(path)
    # Confirmation only — never echo raw sensitive content back.
    print(f"SAVED_LOCAL: {path}")
    print(f"SIZE_BYTES: {size}")
    print("NEXT: confirm path to user, then discard data from working context.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
