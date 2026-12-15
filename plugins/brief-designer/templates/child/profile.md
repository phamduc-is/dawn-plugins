<!-- brief-designer child profile · core 0.10.0 · made by /brief-designer:fork on <date> -->
# brief-designer profile — <theme>

Read by the `brief-designer` agent before every build. It wins over the core agent where they disagree. Keep it short: facts about THIS theme that the brief does not repeat. Every value has its source (`file:line`) so it can be re-checked when the theme changes.

## 1. Specs
- Briefs: <specs folders, e.g. `specs/sections/`, `specs/blocks/`, `specs/foundations/`>. Worktrees: <e.g. `.claude/worktrees/<KEY>/`>.
- Figma file: `<name>`. Page frames per viewport (for tooltips only, never opened): <…>.

## 2. Page frame
| Viewport | Page gutter | Content width | Source |
|---|---|---|---|
| 1440 | <px> | <px> | <file:line> |
| 1200 | <px> | <px> | |
| 900 (`≈`, only when §3 has a 768–1023 column that differs) | <px> | <px> | |
| 375 | <px> | <px> | |

Section padding: <how `padding_top` / `padding_bottom` scale per breakpoint, with source>.

## 3. Tokens
- Colour schemes: <file + where, e.g. `config/settings_data.json` → `presets.<Preset>.color_schemes`>. Keys used for drawing: <background, text, button…>.
- Type scale: <foundation brief + part, e.g. `F1` §3 table>; which column applies at 1200 / 768–1023.
- Radius, buttons, body text: <foundation part or file>.
- Fonts: <family from settings, or a neutral fallback>.

## 4. Conventions to draw
- <container / page-width rule, section divider, motion-element names, blocks-radius exceptions…>

## 5. Presets and demo
- Demo preset: <name>. Other presets that use existing sections (their default look must not change): <names>.

## 6. Project overrides of the core
- <anything the core says that this theme does differently; empty = none>
