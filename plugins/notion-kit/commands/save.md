---
description: Lưu nội dung hội thoại lên Notion bằng sub agent notion-saver. Gõ yêu cầu tự do, ví dụ "đọc 2 cuộc trò chuyện gần nhất, lưu phần prompt caching". Không nêu nơi lưu thì ghi vào folder cha đã cấu hình, mỗi đầu mục một page con
argument-hint: <phạm vi hội thoại> + <việc cần làm trên Notion>
---

Gọi sub agent `notion-kit:notion-saver` bằng Agent tool. Truyền đúng yêu cầu của dev, không diễn giải lại và không tự đọc hội thoại thay nó.

Yêu cầu của dev (nguyên văn):

$ARGUMENTS

Prompt gửi cho agent gồm:
1. Yêu cầu nguyên văn ở trên.
2. Dòng "Script: ${CLAUDE_PLUGIN_ROOT}/scripts/read_turns.py".
3. Không thêm gì khác. Phạm vi đọc và cách lưu do agent tự xử lý; session id nó tự lấy từ `$CLAUDE_CODE_SESSION_ID`.

Nếu phần yêu cầu ở trên rỗng, hỏi dev một câu: muốn lưu phần nào và lưu vào đâu. Chưa gọi agent khi chưa có yêu cầu.

Không truyền `model`: definition của agent đã đặt. Khi agent xong, chuyển báo cáo của nó cho dev: link Notion, lượt đã đọc, những gì đã lưu. Không đọc hay kiểm tra lại nội dung ngoài báo cáo đó, trừ khi dev hỏi.
