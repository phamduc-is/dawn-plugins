# Changelog

Phiên bản là trường `version` trong `.claude-plugin/plugin.json`.

## [0.2.0] - 2026-12-23

- Đầu trang có thanh "Demo store": link demo của từng preset, mở tab mới.
- Link lấy từ `demos` trong `themes.json` nếu dev khai, không thì agent tìm và ghi vào `content/<theme>.json`.
- `build.py` từ chối khi thiếu khai báo `demos`, link không phải https, trùng, hoặc là link admin hay preview theme nháp.

## [0.1.0] - 2026-12-22

Bản đầu: agent `theme-map`, command `/theme-map:map`, script lấy code, trích dữ liệu, dựng trang, và khung trang dùng chung.
