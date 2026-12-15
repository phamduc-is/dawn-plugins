---
description: Sau khi sửa bug xong, tổng hợp bài học thành checklist có checkbox trên Notion (chung ở page gốc, riêng ở page con theo section). Ví dụ "/notion-kit:lesson" hoặc "/notion-kit:lesson section Product Gallery, lượt 4 đến 9"
argument-hint: [tên section/tính năng] [phạm vi lượt] [ghi chú thêm]
---

Gọi sub agent `notion-kit:notion-lessons` bằng Agent tool. Truyền đúng ghi chú của dev, không diễn giải lại và không tự đọc hội thoại hay tự rút bài học thay nó.

Ghi chú của dev (nguyên văn, có thể rỗng):

$ARGUMENTS

Prompt gửi cho agent gồm:
1. "Tổng hợp bài học từ bug vừa sửa xong rồi ghi vào checklist kinh nghiệm trên Notion."
2. Ghi chú của dev nguyên văn ở trên nếu không rỗng (có thể chứa tên section/tính năng, loại task, phạm vi lượt).
3. Dòng "Script: ${CLAUDE_PLUGIN_ROOT}/scripts/read_turns.py".
4. Không thêm gì khác. Phạm vi đọc, quyết định chung hay riêng và cách ghi do agent tự xử lý; session id nó tự lấy từ `$CLAUDE_CODE_SESSION_ID`.

Ghi chú rỗng vẫn gọi agent bình thường; nó tự chọn các lượt liên quan trong session.

Không truyền `model`: definition của agent đã đặt. Khi agent xong, chuyển báo cáo của nó cho dev: link page, từng bài học và nơi đã ghi cùng lý do chọn chung/riêng, mục "gặp lại", phần bị bỏ qua. Không đọc hay kiểm tra lại nội dung Notion ngoài báo cáo đó, trừ khi dev hỏi.
