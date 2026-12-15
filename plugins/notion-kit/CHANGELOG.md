# Changelog

Phiên bản là trường `version` trong `.claude-plugin/plugin.json`.

## [0.1.1] - 2026-12-15

### Changed

- Tác giả trong `plugin.json` đổi từ FoxEcom thành Dawn.

## [0.1.0] - 2026-12-15

Bản đầu tiên.

### Added

- Agent `notion-saver` (sonnet): lưu nội dung hội thoại lên Notion theo yêu cầu, chỉ đọc đúng phạm vi dev chỉ định.
- Agent `notion-lessons` (opus): tổng hợp bài học sau khi sửa bug thành checklist có checkbox, chung ở page gốc "Checklist kinh nghiệm", riêng ở page con theo section/tính năng; gộp mục trùng thành "Gặp lại ở…".
- Lệnh `/notion-kit:save`, `/notion-kit:last`, `/notion-kit:lesson`.
- `scripts/read_turns.py`: đọc N lượt hoặc khoảng lượt của một session từ transcript JSONL.
