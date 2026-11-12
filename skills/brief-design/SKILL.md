---
name: brief-design
description: Build or update the Claude Design review canvas for one design-to-brief brief by delegating to the `brief-designer` subagent (fresh small context — never draws in the main session). Use ONLY when the dev explicitly asks ("/brief-design", "tạo / cập nhật design", "draw the canvas for this brief") — never automatically after writing or editing a brief. First run builds the canvas; later runs on the same brief update the SAME canvas. Usage — /brief-designer:brief-design <name|path> [canvas-url] ["update notes"]
argument-hint: "<brief name or path> [canvas URL] [\"what changed\"]"
---

Delegate the Claude Design canvas for one brief to the **`brief-designer:brief-designer`** agent. `$ARGUMENTS` = `<brief> [canvas-url] ["update notes"]`. **You never draw, write `.dc.html`, or call `Artifact` yourself here** — that is the whole point (the main context is large; every design call would re-read it).

## 0. Read the project config
Read `.claude/brief-designer.json`, then `.claude/brief-designer.local.json` (personal, not committed — its keys override). Both optional. Keys:
- `briefsDir` — default `.briefs`
- `tokens` — path (relative to the repo root, or absolute) to the token mapping file; default `none`
- `language` — on-canvas prose language; default `vi`

If `tokens` is set but the file does not exist, tell the dev and continue with `none`.

## 1. Resolve the brief
- A path (ends in `.md`) → use it as-is.
- A bare name → look for `<briefsDir>/<name>.md` in the main tree, then `.worktrees/*/<briefsDir>/<name>.md` (Glob tool).
- None found → stop and tell the dev. Several found → ask which one (show the paths).

## 2. Resolve the canvas
- A `claude.ai/.../artifact/...` URL in `$ARGUMENTS` wins.
- Else read only the top ~15 lines of the brief and take the `> Claude Design: <URL>` link there, if any.
- No URL anywhere → this is a **first build**.

## 3. Delegate
- **A `brief-designer` instance for this same brief is still alive in this session** → `SendMessage` to it: the update notes from `$ARGUMENTS` (or, if none were given, "re-read the brief and sync the canvas to it"). Do not spawn a second one.
- **Otherwise** → spawn `Agent` with `subagent_type: "brief-designer:brief-designer"` (never `fork` — it would inherit the full context) and a prompt containing ONLY:
  - `brief`: <resolved path>
  - `tokens`: <resolved absolute path, or "none">
  - `language`: <language>
  - `canvas`: <URL, or "none — first build">
  - `update`: <the notes, or "none">
  Do not paste brief content, Figma data, or HTML into the prompt — the agent reads the brief itself.

## 4. After it returns
- First build and the brief has no design link at the top → add `> Claude Design: <URL>` as the first line under the brief's title (the only brief edit this skill makes).
- Relay to the dev (in the project's working language): the canvas URL, the `changed` lines, and the `missing` line. If `missing` is not "none", list those values and say they must be added to the brief (re-read Figma only for a node not fetched before, noting why in the Evidence log) before the next run.
- Never open, read, or republish the canvas yourself.

## Rules for the main session (between runs)
- When a brief change affects the PICTURE (layout, regions, px, setting labels, A/B options) and a canvas exists, just note once per batch of changes: "design not updated — run `/brief-designer:brief-design <name>` when needed". Never message the designer on your own.
- Brief edits that touch only tables/text with no visual effect never need a design update.
- The brief remains the source of truth; builders never build from the canvas.
