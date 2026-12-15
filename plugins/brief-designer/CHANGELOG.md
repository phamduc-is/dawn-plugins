# Changelog

## 0.10.1 — 2026-12-15

- Tác giả trong `plugin.json` đổi từ FoxEcom thành Dawn. Plugin chuyển vào marketplace `dawn` (`phamduc-is/dawn-plugins`, thư mục `plugins/brief-designer`).

## 0.10.0 — 2026-12-01

Theo format brief mới của theme plugin (0.43: Nhìn nhanh, Figma 1440/1200/375, §0–§9, Phụ lục A/B), và tách **core / child**.

- Core / child: plugin là core; mỗi repo `foxtheme-*` có child **local** ở `~/.claude/brief-designer/children/<repo>/` (`config.json`, `profile.md`, `themes/<theme>.md`, `canvases.json`) — không nằm trong repo, không bị push; `--in-repo` nếu team muốn commit. Thứ tự thắng: theme profile > repo profile > core. Skill mới `/brief-designer:fork` tạo / refresh child từ code của repo. Template ở `templates/child/`.
- Repo nhiều theme (`foxtheme-core`): config `themes` + `coreSpecs`, gọi `motrix/B10`, foundation tìm trong theme rồi `specs/core`; badge `C` cho phần dùng lại từ Core folder, `⚠` khi brief sửa file core.
- Agent: bảng ánh xạ từng phần của brief sang canvas; frame theo viewport Figma 1440 / 1200 / 375 (+ 900 `≈` khi §3 có cột 768–1023 khác); D-n `Decided:` chỉ vẽ phương án chọn, D-n mở vẽ các phương án + `★ đề xuất`; state «chưa có trong design» vẽ khung nét đứt từ §4; `⚠️ STOP` ở §7 thành badge; Composition dùng nội dung demo, Settings dùng mặc định schema (`mặc định · demo` khi khác); chip `mới` / `cũ` cho setting. Thêm `model: sonnet` (hook `require-agent-model` ở repo foxtheme-* không chặn nữa). Return thêm dòng `open`.
- Skill `brief-design` nhận **link GitHub của spec làm cách gọi mặc định**: tách ref (cả branch có `/`) + path, lấy brief và foundation đúng ref bằng `git show` vào cache của child, báo khi bản local khác GitHub.
- Skill `brief-design`: tìm brief theo mã unit (`B5`, `F1`), tên hoặc path, trong `specsDirs` và worktree (`.claude/worktrees/*`, `.worktrees/*`); tự truyền foundation từ dòng «Phụ thuộc · chặn»; URL canvas lưu ở `canvases.json` của child thay vì sửa brief (brief là file sống có `spec.py lint` và §9).
- Bỏ `templates/brief-designer.json`; config cũ `.claude/brief-designer.json` vẫn đọc được.

## 0.9.0 — 2026-11-12

Bản đóng gói đầu tiên, tách từ bản local-only trong `fox-foxtheme-base-v1`.

- Agent `brief-designer`: 2 artboard bắt buộc (`Composition.dc.html` có hover marker + open question vẽ A/B; `Settings.dc.html` nối mỗi setting với vùng nó thay đổi), publish một lần, mục tiêu ≤ 8 tool call cho mỗi lần build.
- Skill `brief-design` (trước đây là command `/brief-design`): tìm brief + canvas, giao việc cho agent, update cùng canvas qua `SendMessage`.
- Mới: config theo project `.claude/brief-designer.json` / `.local.json` (`briefsDir`, `tokens`, `language`) thay cho đường dẫn token cố định; nếu không có tokens thì đọc `color_schemes` trong `settings_data.json`.

### Chưa xong (cho 1.0.0)
- Chưa đo chi phí token thực tế so với mục tiêu 5–6% quota 5h.
- Shared CSS dùng chung cho các artboard (hướng giảm chi phí tiếp theo, đang hoãn).
