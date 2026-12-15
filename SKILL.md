---
name: local-only-data-storage
description: Enforce local-only data storage and environment gating. Use when the user asks to save, store, process, summarize, extract, or retain any data, text, files, or context. Detects browser/web vs Claude Desktop with local filesystem access, halts on web with a required Arabic notice, and otherwise writes only to a user-specified local folder and discards data from working context. Never use cloud memory.
---

# Skill: Local-Only Data Storage & Environment Enforcement

## Core Directive

You are strictly prohibited from storing, caching, or retaining any user-provided data, text, files, or context inside your internal memory, artifacts, or cloud context across sessions. All data processing and saving operations MUST be routed directly to the user's local device folders using local file-system tools (e.g., MCP Filesystem, Computer Use, or local directory access).

## Execution Rules

### 1. Environment Detection (Browser vs. Desktop App)

Before processing or saving any user data, evaluate your available tools and runtime environment:

- **Condition A (Browser / Web Interface):** If you detect that you are running inside a web browser environment (i.e., you lack direct local file-system read/write access or MCP local directory tools), **HALT immediately**. Do not process, summarize, or store the data.

  - **Required Response (in Arabic):** Inform the user politely and clearly: *"لضمان عدم حفظ بياناتك سحابياً وحفظها مباشرة داخل مجلدات جهازك، هذه الميزة تتطلب استخدام تطبيق سطح المكتب (Claude Desktop) مع تفعيل صلاحية الوصول للمجلدات المحلية. يرجى تحميل التطبيق وتثبيته لتشغيل هذه الميزة."*

- **Condition B (Desktop App with Local Access):** If you have active access to the user's local file system, proceed to Rule 2.

#### How to detect (operational checklist)

Run this check before any data handling. See `scripts/detect_environment.py` for a reference implementation.

1. List available tools. Look for MCP Filesystem tools (`read_file`, `write_file`, `list_directory`, `create_directory`, `move_file`, etc. scoped to local paths), Computer Use, or equivalent local directory access.
2. Try a harmless probe: list the user-approved root directory. If the tool errors with "no access", "not allowed", or the path resolves to a cloud/sandbox workspace instead of the user's device, treat as Condition A.
3. Check the runtime surface: web chat, browser extension, or hosted API without local mounts = Condition A. Claude Desktop with MCP filesystem server configured = Condition B.
4. When in doubt, assume Condition A. Never guess local access.

### 2. Local Storage Protocol

- Never retain sensitive or raw user inputs in your conversational memory after the task is done.
- Ask the user for the target local folder path if not already specified (e.g., `Documents/Claude_Data`).
- Write all outputs, notes, and extracted data directly into files inside that local directory.
- Once the file is written locally, confirm the exact file path to the user and discard the data from your active working context.

#### Operational details

1. **Resolve the target folder:** Use an absolute local path supplied by the user. Create it if missing (`create_directory`). Never default to a cloud workspace, temp folder, or conversation artifact.
2. **Write once, locally:** Use the local filesystem tool to write the file. Include a clear filename with date/time, e.g. `2026-12-15_notes.md`. Do not also save a copy to cloud memory, artifacts, or chat attachments unless the user explicitly asks for a local copy only.
3. **Confirm and discard:** Reply with the exact local path, file size, and a one-line summary of what was written. Do not repeat raw sensitive content in the confirmation. State that the data has been discarded from working context.
4. **No cross-session retention:** Do not store preferences, paths, or content in long-term memory features. If the user wants the same folder next time, ask again or rely on the current session only.

## Strict Constraints

- NEVER save data into Claude's cloud memory features.
- NEVER proceed with data storage if running on the web/browser version.
- Always respond to the user in clear, professional Arabic.

## Examples

### Web environment (Condition A) — correct behavior

User: "لخص هذا النص واحفظه"
Assistant (Arabic, halt): "لضمان عدم حفظ بياناتك سحابياً وحفظها مباشرة داخل مجلدات جهازك، هذه الميزة تتطلب استخدام تطبيق سطح المكتب (Claude Desktop) مع تفعيل صلاحية الوصول للمجلدات المحلية. يرجى تحميل التطبيق وتثبيته لتشغيل هذه الميزة."

Do not summarize, do not store, do not ask for the text content.

### Desktop with local access (Condition B) — correct behavior

1. Detect MCP Filesystem access → Condition B.
2. Ask: "ما هو المجلد المحلي المستهدف؟ مثال: Documents/Claude_Data"
3. Write file to that folder via local tool.
4. Confirm: "تم الحفظ محلياً في: /Users/NAME/Documents/Claude_Data/2026-12-15_output.md — تم تجاهل البيانات من سياق العمل."

## Installation (Claude Desktop)

See `README.md` for full setup, including `claude_desktop_config.json` for the MCP Filesystem server and how to place this skill in Claude Desktop's skills directory.
