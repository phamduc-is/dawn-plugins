# notion-kit

Plugin Claude Code để lưu nội dung từ session lên Notion bằng sub agent. Sub agent chỉ đọc đúng các lượt hội thoại dev chỉ định (ví dụ "2 cuộc trò chuyện gần nhất"), không đọc cả session.

## Có gì

| Lệnh | Agent | Việc |
|---|---|---|
| `/notion-kit:save <yêu cầu>` | `notion-saver` (sonnet) | Đọc phạm vi hội thoại dev nêu, chia thành các đầu mục, mỗi đầu mục một page con trong folder cha (thêm vào page con cùng chủ đề nếu đã có). Dev chỉ nơi khác thì ghi vào đó |
| `/notion-kit:last [N] [ghi chú]` | `notion-saver` | Lối tắt: lưu N lượt gần nhất theo đích mặc định |
| `/notion-kit:lesson [section] [lượt] [ghi chú]` | `notion-lessons` (opus) | Sau khi sửa bug xong: rút bài học, đánh giá có lặp lại ở nơi khác không, ghi thành checklist có checkbox |

Cũng gọi được bằng lời: "gọi notion-saver lưu 2 cuộc gần nhất lên Notion".

"Cuộc trò chuyện" nghĩa là một lượt: một tin nhắn của dev cùng mọi phản hồi của Claude cho tới tin nhắn kế tiếp. Lượt cuối (chính lệnh đang chạy) tự bị bỏ.

## Checklist kinh nghiệm (`notion-lessons`)

- Bài học có thể lặp lại ở section, tính năng hoặc loại task khác: ghi ở page gốc **Checklist kinh nghiệm**, theo nhóm loại task (`Mọi loại task`, `Create section`, `Improve section`, `Fix bug`…).
- Bài học riêng một section hoặc tính năng: ghi ở page con tên `Section: <Tên>` hoặc `Tính năng: <Tên>`.
- Mỗi mục là một checkbox chưa tick, kèm triệu chứng, nguyên nhân gốc, nguồn. Cùng nguyên nhân đã có thì thêm dòng "Gặp lại ở…" thay vì tạo mục trùng.
- Chỉ ghi bug đã sửa và đã xác nhận. Agent không ghi đè, không xoá, không đổi tick cũ.
- Page gốc lấy từ `lessons.root_page_url` trong config (xem phần Cấu hình). Chưa cấu hình thì agent tìm page tên "Checklist kinh nghiệm", không có thì tạo nó dạng private draft và lưu link vào config.

## Cấu hình

Mỗi người tự đặt đích lưu trong `~/.claude/notion-kit/config.json`:

```json
{
  "saver": { "root_page_url": "<link page folder cha cho notion-saver>" },
  "lessons": { "root_page_url": "<link page gốc checklist cho notion-lessons>" }
}
```

- `saver.root_page_url`: folder cha. Mỗi đầu mục nội dung thành một page con; page con cùng chủ đề đã có thì thêm vào cuối, mỗi lần ghi là một khối `## <ngày> · <ý chính>`. Thiếu khoá này thì lưu thành private draft.
- `lessons.root_page_url`: page gốc checklist (mục chung ghi thẳng vào đây, mục riêng thành page con theo section/tính năng).

## Yêu cầu

1. Notion MCP đã authorize (`/mcp` → `plugin:Notion:notion` → Authenticate).
2. Python 3 (script đọc transcript, chỉ dùng thư viện chuẩn).
3. Nên allow sẵn các tool Notion trong `~/.claude/settings.json` để khỏi bị hỏi duyệt mỗi lần:

```json
{
  "permissions": {
    "allow": [
      "mcp__plugin_Notion_notion__notion-search",
      "mcp__plugin_Notion_notion__notion-fetch",
      "mcp__plugin_Notion_notion__notion-create-pages",
      "mcp__plugin_Notion_notion__notion-update-page"
    ],
    "ask": [
      "mcp__plugin_Notion_notion__notion-delete-pages",
      "mcp__plugin_Notion_notion__notion-delete-databases"
    ]
  }
}
```

Nếu Notion MCP của bạn có tên khác (ví dụ cài qua connector), đổi phần `plugin_Notion_notion` cho khớp.

## Cài

Cài qua marketplace `dawn` (repo private `phamduc-is/dawn-plugins`, plugin nằm ở `plugins/notion-kit`):

```
/plugin marketplace add phamduc-is/dawn-plugins
/plugin install notion-kit@dawn
```

Cài từ bản clone local của dawn-plugins:

```
/plugin marketplace add /đường/dẫn/tới/dawn-plugins
/plugin install notion-kit@dawn
```

Chạy thử không cần cài: `claude --plugin-dir /đường/dẫn/tới/dawn-plugins/plugins/notion-kit`.

Sau khi cài hoặc cập nhật cần mở session mới (hoặc `/reload-plugins`) để lệnh và agent được nạp.

## Cách hoạt động

`scripts/read_turns.py` đọc transcript của session (`~/.claude/projects/*/<session-id>.jsonl`) và in ra đúng các lượt được chọn (`--list`, `--last N`, `--range A-B`, `--detail text|brief|full`). Agent chỉ dùng script này để đọc hội thoại. Session id lấy từ `$CLAUDE_CODE_SESSION_ID`.

## Giới hạn đã biết

- Phần ghi lên Notion (checkbox lồng chi tiết, chèn đúng nhóm, tạo page con) chưa được kiểm chứng với bug thật ở bản 0.1.0.
- Agent tìm script bằng đường dẫn lệnh truyền vào, nếu không có thì tìm trong `~/.claude/plugins/cache/*/notion-kit/*/scripts/`.
