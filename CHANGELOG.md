# Changelog

## 0.9.0 — 2026-11-12

Bản đóng gói đầu tiên, tách từ bản local-only trong `fox-foxtheme-base-v1`.

- Agent `brief-designer`: 2 artboard bắt buộc (`Composition.dc.html` có hover marker + open question vẽ A/B; `Settings.dc.html` nối mỗi setting với vùng nó thay đổi), publish một lần, mục tiêu ≤ 8 tool call cho mỗi lần build.
- Skill `brief-design` (trước đây là command `/brief-design`): tìm brief + canvas, giao việc cho agent, update cùng canvas qua `SendMessage`.
- Mới: config theo project `.claude/brief-designer.json` / `.local.json` (`briefsDir`, `tokens`, `language`) thay cho đường dẫn token cố định; nếu không có tokens thì đọc `color_schemes` trong `settings_data.json`.

### Chưa xong (cho 1.0.0)
- Chưa đo chi phí token thực tế so với mục tiêu 5–6% quota 5h.
- Shared CSS dùng chung cho các artboard (hướng giảm chi phí tiếp theo, đang hoãn).
