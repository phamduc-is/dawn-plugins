# brief-designer

Plugin Claude Code vẽ **Claude Design review canvas** cho MỘT brief (unit spec §0–§9 của theme plugin FoxEcom, vd `specs/sections/B5-highlight-text-with-image.md`), để dev nhìn thấy unit sẽ trông thế nào ở 1440 / 1200 / 375, mỗi phần lấy từ đâu, mỗi setting đổi vùng nào và quyết định nào còn mở — **trước khi build**.

Toàn bộ việc vẽ chạy trong subagent `brief-designer` với context nhỏ, không chạy trong main session (context 200k+). Chi phí nằm ở số lần gọi tool nhân với kích thước context, không nằm ở kích thước HTML.

## Core và child

| Lớp | Ở đâu | Chứa gì | Ai sửa |
|---|---|---|---|
| **Core** | plugin này | agent (cách đọc brief §0–§9, 2 artboard, marker/tooltip, ngân sách tool call), skill `brief-design`, skill `fork`, template child | sửa ở repo này, release theo version |
| **Child** | **local**, ngoài repo: `~/.claude/brief-designer/children/<repo>/` | `config.json` (thư mục specs, worktree, ngôn ngữ, model) + `profile.md` (lề trang, padding section, token, preset, quy ước, mỗi giá trị kèm `file:line`) + `themes/<theme>.md` cho repo nhiều theme + `canvases.json` (URL canvas) | dev trên máy mình; không nằm trong repo nên không bao giờ bị push |

Agent đọc profile mỗi lần build; thứ tự thắng: **theme profile > repo profile > core**. `<repo>` là tên thư mục main checkout, nên mọi worktree của repo dùng chung một child. Muốn chia sẻ cho team thì `fork --in-repo` ghi vào `.claude/brief-designer/` trong repo (tuỳ chọn, phải tự commit qua branch riêng). Core cập nhật qua plugin, child không bị ghi đè: `/brief-designer:fork --refresh` chỉ cập nhật các fact có nguồn đã đổi và giữ phần §6 «Project overrides».

## Gồm những gì

| Thành phần | Tên khi gọi | Vai trò |
|---|---|---|
| Skill | `/brief-designer:brief-design` | Tìm brief (theo mã `B5` / `motrix/B10`, tên, hoặc path; cả trong worktree), foundation nó cần, canvas cũ; giao việc cho agent; lưu link canvas |
| Skill | `/brief-designer:fork` | Tạo / refresh child cho repo hiện tại từ chính code của repo |
| Agent | `brief-designer:brief-designer` | Đọc profile + brief + đúng phần token cần, vẽ 2 artboard, publish **một lần**, trả về URL (`model: sonnet`) |

Canvas có 2 artboard bắt buộc:
- **`Composition.dc.html`**: base strip (với unit mở rộng section có sẵn: «Hôm nay (mặc định)» cạnh «Sau (demo)»), một frame cho mỗi viewport Figma 1440 / 1200 / 375 (thêm 900 `≈` khi §3 có cột 768–1023 khác), states strip (state trong bảng Figma và §4, kể cả state «chưa có trong design»), dải Figma → làm. Redline là marker kèm tooltip. D-n chưa chốt vẽ các phương án cạnh nhau, `★ đề xuất`; D-n đã `Decided:` chỉ vẽ phương án được chọn; `⚠️ STOP` ở §7 thành badge `⚠`.
- **`Settings.dc.html`**: settings panel như Theme Editor từ §2; mỗi setting có «Áp dụng cho: …», chip `mới` / `cũ`, `mặc định · demo` khi khác nhau, nối với vùng trên thumbnail (hover để highlight).

## Yêu cầu

- Brief theo template của theme plugin (`templates/spec.md`: Nhìn nhanh, bảng Figma 1440/1200/375, §0–§9, Phụ lục A/B). Agent **không bao giờ đọc Figma**: giá trị nào brief chưa có thì agent báo trong dòng `missing`.
- Tài khoản claude.ai có Artifact / Claude Design (tool `Artifact`).

## Cài đặt

```text
/plugin marketplace add phamduc-is/brief-designer
/plugin install brief-designer@brief-designer
```

Cập nhật lên version mới:

```text
/plugin marketplace update brief-designer
```

Dev local (sửa plugin rồi thử ngay, không cần push):

```bash
claude --plugin-dir /path/to/brief-designer
```

## Tạo child cho một repo theme

Trong repo `foxtheme-*` (branch nào cũng được, kể cả `main` — child không ghi vào repo):

```text
/brief-designer:fork
```

Skill đọc `AGENTS.md` (dòng Specs, Core folder, bảng Themes), SCSS layout (lề trang, breakpoint, padding section), `config/settings_data.json` của từng theme (preset demo, color schemes), foundation `F*` / `X*` (thang chữ, bảng tra token), rồi viết child vào `~/.claude/brief-designer/children/<repo>/` từ [templates/child/](templates/child/). Giá trị không tìm thấy ghi `?`.

Repo nhiều theme (`foxtheme-core`: `core/` + `themes/motrix/`, specs ở `specs/motrix/` và `specs/core/`): config có `themes` + `coreSpecs` (mẫu [config.multi-theme.json](templates/child/config.multi-theme.json)), mỗi theme một `themes/<theme>.md`. Gọi brief bằng `motrix/B10` hoặc `B10` (skill chọn theme theo key Jira của worktree, không rõ thì hỏi). Phần dùng lại từ `core/` có badge `C`; file `core/` bị sửa thì có `⚠` «ảnh hưởng mọi theme».

`config.json`:

| Key | Mặc định | Ý nghĩa |
|---|---|---|
| `coreVersion` | version plugin lúc fork | để `fork --refresh` biết child cũ đến đâu |
| `specsDirs` | `["specs"]` | thư mục chứa brief (repo một theme) |
| `themes` · `coreSpecs` | không đặt | repo nhiều theme: `{"motrix": {"specs": "specs/motrix", "profile": "themes/motrix.md"}}` · `specs/core` |
| `worktreeGlobs` | `[".claude/worktrees/*", ".worktrees/*"]` | worktree cũng được tìm brief |
| `profile` | `profile.md` | repo profile, tương đối theo thư mục child |
| `language` | `vi` | ngôn ngữ chữ trên canvas (technical term, id, px giữ tiếng Anh) |
| `model` | không đặt | override model của agent (mặc định `sonnet` trong definition) |
| `canvasLinks` | `sidecar` | `sidecar`: URL canvas lưu ở `canvases.json` của child, không sửa brief; `brief`: dòng `> Claude Design: <URL>` dưới tiêu đề (kiểu cũ) |

`config.local.json` cạnh `config.json` override nếu có. Thứ tự tìm child: local → `.claude/brief-designer/` trong repo → config cũ `.claude/brief-designer.json` (0.9.x, skill sẽ nhắc chạy `fork`).

## Cách dùng

**Mặc định: dán link GitHub của spec.**

```text
/brief-designer:brief-design https://github.com/foxecomofficial/foxtheme-hyper/blob/main/specs/sections/B5-highlight-text-with-image.md
/brief-designer:brief-design https://github.com/foxecomofficial/foxtheme-hyper/blob/improve/HYPER-189-highlight-text-scroll-fill/specs/sections/B5-highlight-text-with-image.md "D-3 đổi sang A"
```

- Skill `git fetch`, tách ref (branch có `/` vẫn được) và path, rồi lấy brief + foundation **đúng ref đó** bằng `git show` vào `~/.claude/brief-designer/children/<repo>/cache/`. Checkout và worktree của dev không bị đụng tới, main local chậm hay không cũng không sao.
- Session phải mở trong repo của link, hoặc repo đó nằm cạnh repo hiện tại (`../foxtheme-hyper`).
- Bản local khác GitHub → skill báo một dòng rồi vẫn vẽ theo GitHub.

Vẽ bản local (có sửa chưa push) thì gọi bằng mã, tên hoặc path:

```text
/brief-designer:brief-design B5
/brief-designer:brief-design specs/sections/B4-countdown-promo-banner.md "§3 gap 1200 68 → 80"
```

- Lần chạy đầu: build canvas, lưu URL vào `canvases.json` của child.
- Các lần sau: update **đúng canvas đó** (cùng URL). Agent của brief đó còn chạy trong session thì skill `SendMessage` cho nó.
- Chỉ chạy khi dev yêu cầu. Không tự chạy sau `/theme:spec` hay sau khi sửa brief.
- Canvas là artifact private: muốn reviewer xem thì share từ claude.ai.

## Versioning

- Version nằm trong `.claude-plugin/plugin.json` và `.claude-plugin/marketplace.json`. Hai chỗ phải giống nhau.
- Mỗi lần release: tăng version (semver), ghi vào [CHANGELOG.md](CHANGELOG.md), commit, tag `vX.Y.Z`, push kèm tag. Đổi cấu trúc `templates/child/` → ghi rõ trong CHANGELOG để các child chạy `fork --refresh`.
- `0.x`: spec canvas còn có thể thay đổi. Lên `1.0.0` khi đã đo xong ngân sách token và spec ổn định.
