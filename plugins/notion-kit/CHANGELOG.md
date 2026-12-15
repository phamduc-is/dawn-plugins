# Changelog

Phiên bản là trường `version` trong `.claude-plugin/plugin.json`.

## [0.2.0] - 2026-12-15

Đích lưu cấu hình được cho từng agent, và `notion-saver` chia nội dung thành các page con theo đầu mục.

### Changed

- `notion-saver`: đọc `saver.root_page_url` trong `~/.claude/notion-kit/config.json` làm folder cha; nội dung đã đọc chia thành các đầu mục, mỗi đầu mục một page con (page con cùng chủ đề đã có thì thêm vào cuối, mỗi lần ghi một khối `## <ngày> · <ý chính>`). Dev chỉ nơi lưu khác thì ghi vào đó; không có cấu hình thì private draft như trước.
- `notion-lessons`: page gốc đọc từ `lessons.root_page_url` (vẫn đọc khoá `root_page_url` cũ), dùng đúng page đã cấu hình dù tên khác "Checklist kinh nghiệm". Mục "dev tự rút ra" bỏ các dòng Triệu chứng / Nguyên nhân gốc khi không có thông tin.
- `/notion-kit:save`, `/notion-kit:last`, README: theo đích mặc định mới.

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
