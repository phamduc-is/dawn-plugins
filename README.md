# brief-designer

Plugin Claude Code vẽ **Claude Design review canvas** cho MỘT brief của `design-to-brief`, để dev nhìn thấy section/block sẽ trông thế nào, mỗi phần lấy từ đâu và mỗi setting đổi vùng nào — **trước khi build**.

Toàn bộ việc vẽ chạy trong subagent `brief-designer` với context nhỏ, không chạy trong main session (context 200k+). Lý do: chi phí nằm ở số lần gọi tool nhân với kích thước context, chứ không nằm ở kích thước HTML.

## Gồm những gì

| Thành phần | Tên khi gọi | Vai trò |
|---|---|---|
| Skill | `/brief-designer:brief-design` | Tìm brief + canvas, đọc config, giao việc cho agent, gắn link canvas lên đầu brief |
| Agent | `brief-designer:brief-designer` | Đọc brief + token mapping, vẽ 2 artboard, publish **một lần**, trả về URL |

Canvas có 2 artboard bắt buộc:
- **`Composition.dc.html`**: base strip (reuse / mirror / new) + bản ghép desktop và mobile 375. Redline hiện dưới dạng marker kèm tooltip (spacing, size, source, typography, caveat). Open question được vẽ A/B ngay cạnh vùng liên quan.
- **`Settings.dc.html`**: settings panel như trong Theme Editor; mỗi setting ghi rõ "áp dụng cho: …" và được nối với vùng tương ứng trên thumbnail (hover để highlight).

## Yêu cầu

- Brief theo format của skill `design-to-brief` (FoxTheme toolkit): bảng Spacing/Typography có node id, Evidence log, settings tree, implementation map, open questions. Agent **không bao giờ đọc Figma**: giá trị nào brief chưa có thì agent báo trong dòng `missing`.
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

## Config theo project (tuỳ chọn)

Tạo `.claude/brief-designer.json` trong repo theme (commit được). Có thể thêm `.claude/brief-designer.local.json` cho cấu hình cá nhân; file này override file kia và không nên commit. Mẫu: [templates/brief-designer.json](templates/brief-designer.json).

| Key | Mặc định | Ý nghĩa |
|---|---|---|
| `briefsDir` | `.briefs` | Thư mục chứa brief |
| `tokens` | `none` | File token mapping: color scheme id → màu, heading size → type preset. Đường dẫn tương đối theo repo root hoặc tuyệt đối. Nếu là `none`, agent đọc `color_schemes` trong `config/settings_data.json` |
| `language` | `vi` | Ngôn ngữ của chữ trên canvas (technical term, id và px vẫn giữ tiếng Anh) |

## Cách dùng

```text
/brief-designer:brief-design collage-section
/brief-designer:brief-design .briefs/collage-section.md
/brief-designer:brief-design collage-section "Q2 chốt A: ảnh full-bleed; row_gap 24 → 16"
```

- Lần chạy đầu: build canvas, rồi thêm `> Claude Design: <URL>` vào đầu brief.
- Các lần sau: update **đúng canvas đó** (cùng URL). Nếu agent của brief đó vẫn còn chạy trong session, skill gửi `SendMessage` cho nó thay vì spawn agent mới.
- Chỉ chạy khi dev yêu cầu. Agent không tự chạy sau `design-to-brief` hay sau khi sửa brief.

### Gợi ý thêm vào `CLAUDE.md` / `CLAUDE.local.md` của project

```markdown
## design-to-brief → Claude Design (plugin brief-designer)
- After writing a brief draft, end with one line suggesting `/brief-designer:brief-design <name>` and stop — never spawn the designer on your own.
- Read Figma ONCE at design-to-brief step 1 (template frame + component desktop/mobile/variants, full depth) and record every spacing/typography value WITH its node id in the brief; the designer builds only from those tables.
```

## Versioning

- Version nằm trong `.claude-plugin/plugin.json` và `.claude-plugin/marketplace.json`. Hai chỗ phải giống nhau.
- Mỗi lần release: tăng version (semver), ghi vào [CHANGELOG.md](CHANGELOG.md), commit, tag `vX.Y.Z`, push kèm tag.
- `0.x`: spec canvas còn có thể thay đổi. Lên `1.0.0` khi đã đo xong ngân sách token (mục tiêu 5–6% quota 5h mỗi lần chạy) và spec ổn định.
