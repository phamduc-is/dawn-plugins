---
name: brief-design
description: Build or update the Claude Design review canvas for one theme brief (unit spec of the FoxEcom theme plugin, e.g. specs/sections/B5-….md, specs/motrix/sections/B10-….md) by delegating to the `brief-designer` subagent (fresh small context — never draws in the main session). Use ONLY when the dev explicitly asks ("/brief-design", "tạo / cập nhật design", "vẽ canvas cho B5") — never automatically after /theme:spec or after editing a brief. First run builds the canvas; later runs on the same brief update the SAME canvas. Usage — /brief-designer:brief-design <GitHub link to the brief (default) | code | theme/code | name | path> [canvas-url] ["update notes"]
argument-hint: "<https://github.com/…/blob/main/specs/sections/B5-….md | B5 | path.md> [canvas URL] [\"what changed\"]"
---

Delegate the Claude Design canvas for one brief to the **`brief-designer:brief-designer`** agent. `$ARGUMENTS` = `<brief> [canvas-url] ["update notes"]`; `<brief>` is usually a GitHub link (`github.com/…/blob/…`), and a `claude.ai` link is always the canvas. **You never draw, write `.dc.html`, or call `Artifact` yourself here** — the main context is large; every design call would re-read it.

## 0. Find the child
`<repo>` = folder name of the main checkout (the parent of `git rev-parse --path-format=absolute --git-common-dir`), so every worktree of a repo finds the same child. First found wins:
1. **Local child (default)**: `~/.claude/brief-designer/children/<repo>/` — made by `/brief-designer:fork`, never inside the repo, never pushed.
2. **Shared child (opt-in)**: `.claude/brief-designer/` in the repo — only when a team chose to commit one (`fork --in-repo`).
3. **Legacy (0.9.x)**: `.claude/brief-designer.json` (+ `.local.json`).
4. Nothing → defaults.

Case 3 or 4 → tell the dev once: "chưa có child cho repo này — chạy `/brief-designer:fork`". In the child folder, `config.local.json` (if any) overrides `config.json`.

Config keys (defaults in brackets):
- `specsDirs` [`["specs"]`] — folders holding briefs, single-theme repo.
- `themes` [unset] — multi-theme repo only: `{"<theme>": {"specs": "specs/<theme>", "profile": "themes/<theme>.md"}}`; plus `coreSpecs` (e.g. `specs/core`) for the core's foundations.
- `worktreeGlobs` [`[".claude/worktrees/*", ".worktrees/*"]`] — worktrees to search too.
- `profile` [`profile.md`] — repo profile, relative to the child folder; missing → `none`.
- `language` [`vi`].
- `model` [unset] — pass as the Agent `model` only when set; otherwise the agent definition decides (`sonnet`).
- `canvasLinks` [`sidecar`] — `sidecar`: URLs in `canvases.json` of the child folder (a shared in-repo child keeps them in `~/.claude/brief-designer/children/<repo>/canvases.json` anyway, so URLs are never committed); `brief`: a `> Claude Design: <URL>` line under the title (legacy — it is a brief change, so it needs a §9 line in theme repos).
- legacy `briefsDir` → `specsDirs: [briefsDir]`; legacy `tokens` → passed in the prompt as an extra token source.

## 1. Resolve the brief (and the theme)
- **A GitHub link (the default way to call this skill)** `https://github.com/<owner>/<repo>/blob/<ref>/<path>.md` → step 1a. The GitHub version is the source of truth, not the local copy.
- A path ending in `.md` → use it as-is (local, may hold unpushed edits). Multi-theme: its theme is the `specs/<theme>/` folder in the path.
- `<theme>/<CODE>` (e.g. `motrix/B10`) → search only that theme's specs folder.
- A unit code (`B5`, `F1`, `X3`) or a name → Glob `<dir>/**/<CODE>-*.md` or `<dir>/**/*-<name>.md` (also `<name>.md`) in every specs folder (single: `specsDirs`; multi: each theme's `specs` + `coreSpecs`), in the main tree, then in each `worktreeGlobs` folder.
- Multi-theme and the code exists in several themes → pick the theme whose Jira key prefix matches the current worktree/branch name (e.g. `MOTRIX-189` → `motrix`); still ambiguous → ask, showing the paths.
- Same brief in the main tree and a worktree → prefer the worktree whose folder name matches the issue key in the brief's «Ước lượng · Jira» row (grep that row only), else the newest by mtime; say which one you used. None → stop and tell the dev.

### 1a. From a GitHub link
1. **Repo**: the checkout whose `origin` URL contains `<owner>/<repo>` — the current repo first, else the sibling folder `../<repo>`. Neither → stop: "mở session trong repo `<repo>` (hoặc clone nó cạnh repo hiện tại)". All later git commands and the child lookup (step 0) use that checkout.
2. **Ref and path**: `git fetch -q origin`, then split what follows `blob/` at each `/`: the shortest prefix for which `git rev-parse --verify -q origin/<prefix>` succeeds (or a 7–40 hex commit sha that `git cat-file -e` finds) is `<ref>`, the rest is `<path>`. Branch names may contain `/` (`improve/HYPER-189-…`). Nothing matches → stop. If a local branch of that name exists (`git rev-parse --verify -q refs/heads/<prefix>`), say "branch `<prefix>` chưa push lên GitHub — gọi bằng mã hoặc path để vẽ bản local"; otherwise say the ref was not found (no access to the private repo, or a deleted branch).
3. **Copy**: `git show <origin/ref or sha>:<path>` into `~/.claude/brief-designer/children/<repo>/cache/<ref with / → _>/<path>` (overwrite). The dev's checkouts and worktrees are never touched. Do the same for each foundation in step 3 (same ref; from the same specs tree or `coreSpecs`).
4. **Local drift**: if a local copy of `<path>` exists (main checkout, or the worktree on that branch), compare it with the copy; different → one line: "bản local khác GitHub (`<ref>`): đang vẽ theo GitHub; muốn vẽ bản local thì gọi bằng path". Do not stop.
5. Theme (multi-theme): from `specs/<theme>/` in `<path>`. §1 `file:line` evidence is read from the local checkout; if it is behind `<ref>`, say so in the same drift line.

## 2. Resolve the canvas
- A `claude.ai/.../artifact/...` URL in `$ARGUMENTS` wins.
- Else `sidecar` → look up the key `<theme>/<CODE> <name>` (single-theme: `<CODE> <name>`) in `canvases.json`; `brief` → read the top ~15 lines for `> Claude Design: <URL>`. Check the other place too, for briefs made with the other mode.
- No URL → **first build**.

## 3. Resolve the foundations
Grep the brief's «Phụ thuộc · chặn» row: codes after `cần` (e.g. `F1, F2, X1`). Resolve each with step 1's lookup: same tree and same theme as the brief first, then `coreSpecs`. Brief from a GitHub link → find each foundation in `git ls-tree -r --name-only <ref> -- <specs dir>` and copy it from the same ref (step 1a.3), never from the local checkout. Pass the paths; unknown codes are dropped (the profile can name more token sources).

## 4. Delegate
- **A `brief-designer` instance for this same brief is still alive in this session** → `SendMessage` to it: the update notes from `$ARGUMENTS` (none given → "re-read §9 Thay đổi and §0 of the brief and sync the canvas"). Do not spawn a second one.
- **Otherwise** → `Agent` with `subagent_type: "brief-designer:brief-designer"` (never `fork`), `model` only if the config sets it, and a prompt containing ONLY:
  - `brief`: <resolved absolute path>
  - `repo`: <absolute path of the checkout: the worktree the brief is in, else the main checkout of step 0 / 1a.1>
  - `profile`: <absolute path of the repo profile, or "none">
  - `themeProfile`: <absolute path of the theme profile, or "none">
  - `foundations`: <absolute paths, or "none">
  - `language`: <language>
  - `canvas`: <URL, or "none — first build">
  - `update`: <the notes, or "none">
  - `tokens`: <legacy token file, only if the config has one>
  Never paste brief content, Figma data or HTML into the prompt.

## 5. After it returns
- First build → store the URL: `sidecar` → add the key → URL to `canvases.json` (create it); `brief` → add `> Claude Design: <URL>` as the line right after the title.
- Relay to the dev (in the project's working language): the URL, the `changed` lines, `missing`, `open`. If `missing` is not "none", say those values must be added to the brief (with a §9 line) before the next run. Remind once that the canvas is private until shared from claude.ai.
- Never open, read, or republish the canvas yourself.

## Rules for the main session (between runs)
- When a brief change affects the PICTURE (a §3 value, a §2 setting, an answered D-n, a new state) and a canvas exists, note once per batch of changes: "canvas chưa cập nhật — chạy `/brief-designer:brief-design <CODE>` khi cần". Never message the designer on your own.
- Edits to §5–§8 or the appendix with no visual effect never need a canvas update.
- The brief stays the source of truth; builders never build from the canvas.
