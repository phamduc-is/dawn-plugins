---
name: fork
description: Create or refresh the brief-designer CHILD of the current theme repo (foxtheme-*): config + profile(s) filled from the repo itself (AGENTS.md Theme workflow, specs folders, foundations, page gutters, colour schemes, presets) so the core `brief-designer` agent draws this theme correctly. By default the child is LOCAL ONLY — written to ~/.claude/brief-designer/children/<repo>/, never inside the repo, never pushed. Handles multi-theme repos (foxtheme-core: one profile per theme). Use when the dev types /brief-designer:fork, says "fork brief-designer vào repo này", "tạo child brief-designer", or after a core update ("cập nhật child brief-designer").
argument-hint: "[--refresh] [--in-repo]"
---

Make (or refresh with `--refresh`) this repo's **child** of brief-designer. The core (this plugin) holds the rules every theme shares; the child holds what only this repo knows. The agent reads the child's profile(s) on every build and they win over the core.

## Where the child goes
- **Default — local only**: `~/.claude/brief-designer/children/<repo>/`, `<repo>` = folder name of the main checkout (parent of `git rev-parse --path-format=absolute --git-common-dir`). Nothing is written inside the repo: no `.gitignore` change, no branch needed, the theme guard on `main` is not involved, every worktree of the repo shares it.
- **`--in-repo`** (only when the dev asks to share it with the team): `.claude/brief-designer/` in the repo. A theme repo blocks edits on `main` in the main checkout: say so and ask before creating a branch/worktree; never commit.

Layout:
```
children/<repo>/
  config.json        # from templates/child/config.json
  profile.md         # repo profile (single-theme: everything; multi-theme: Core folder facts only)
  themes/<theme>.md  # multi-theme only: one per theme in AGENTS.md «### Themes»
  canvases.json      # written by brief-design (canvas URLs)
```

## 0. Check
- The repo root has `AGENTS.md` with a Theme workflow section, or a `specs/` folder. Neither → say this does not look like a theme repo and stop.
- Child exists and no `--refresh` → show its `coreVersion` vs this plugin's version (`.claude-plugin/plugin.json`) and ask: refresh, or stop.
- Legacy `.claude/brief-designer.json` or an in-repo `.claude/brief-designer/` exists → carry its keys over and say the old one can be removed after review (do not remove it).

## 1. Read the repo (Grep/Read only the lines needed)
- `AGENTS.md`: Theme workflow rows `Specs`, `Core folder`, the `### Themes` table (theme → folder). Core folder set + themes listed → **multi-theme**: `themes` + `coreSpecs` in config, one theme profile each.
- Specs: list briefs (codes + names) per specs folder; find the foundation briefs (`F*`, `X*`) and which parts hold type scale, radius, buttons, spacing (a §3 table with `h1`…, a Phụ lục B lookup table).
- Page frame per theme: the layout SCSS (`page-width`, `--page-padding` / `--page-gutter`, breakpoint map; multi-theme: under `themes/<theme>/src/scss/` and `core/src/scss/`) → gutter and content width at 1440 / 1200 / 900 / 375; section padding formula.
- Per theme: `config/settings_data.json` (multi-theme: `themes/<theme>/config/`): `current` (a preset name or an object) and `presets.<name>.color_schemes` → demo preset and its schemes; `page_width`, corner radius, fonts.
- Worktree folders that exist: `.claude/worktrees/`, `.worktrees/`.

Every value written into a profile carries its source `file:line`. A value not found → `?`, listed in the report; never guess.

## 2. Write
- `config.json` from `templates/child/config.json` (`coreVersion` = this plugin's version; `specsDirs`, or `themes` + `coreSpecs`; `worktreeGlobs`).
- `profile.md` (and `themes/<theme>.md`) from `templates/child/profile.md`, every `<…>` filled or `?`. Multi-theme: the repo profile keeps only what is shared (Core folder path and its conventions, worktrees); page frame, tokens, presets go in each theme profile. Each file under ~120 lines: facts, not rules the core already has.
- `--refresh`: keep §6 «Project overrides» and any hand-written line; update only facts whose source changed; bump `coreVersion`; show a short diff.

## 3. Report (in the project's working language)
- Where the child is, the files, and the `?` values left.
- Next step: review the profile(s), then `/brief-designer:brief-design <CODE>` (multi-theme: `<theme>/<CODE>`).
