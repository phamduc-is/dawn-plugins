---
description: Lối tắt - lưu N cuộc trò chuyện gần nhất của session này lên Notion (mặc định vào folder cha đã cấu hình, mỗi đầu mục một page con). Ví dụ "/notion-kit:last 2" hoặc "/notion-kit:last 3 tóm tắt thành checklist"
argument-hint: [N] [ghi chú thêm về cách lưu]
---

Gọi sub agent `notion-kit:notion-saver` bằng Agent tool.

Đối số của dev: $ARGUMENTS

Cách hiểu đối số:
- Số đầu tiên (nếu có) là N, số cuộc trò chuyện gần nhất cần lưu. Không có số thì N = 1.
- Phần chữ còn lại (nếu có) là ghi chú về cách lưu hoặc nơi lưu. Không có thì để agent lưu theo đích mặc định: folder cha trong config, nếu chưa cấu hình thì private draft.

Prompt gửi cho agent gồm:
1. "Đọc N cuộc trò chuyện gần nhất rồi lưu lên Notion." (thay N bằng số thật), kèm phần ghi chú của dev nguyên văn nếu có.
2. Dòng "Script: ${CLAUDE_PLUGIN_ROOT}/scripts/read_turns.py".

Không truyền `model`: definition của agent đã đặt. Không tự đọc hội thoại thay agent. Khi agent xong, chuyển báo cáo của nó cho dev: link Notion, lượt đã đọc, những gì đã lưu.
