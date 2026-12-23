# dawn-plugins

Marketplace `dawn`: các plugin Claude Code của Dawn cho công việc theme FoxEcom. Mỗi plugin nằm trong `plugins/<tên>/`, danh mục ở `.claude-plugin/marketplace.json`.

| Plugin | Thư mục | Việc |
|---|---|---|
| `brief-designer` | [`plugins/brief-designer`](plugins/brief-designer) | Claude Design review canvas cho brief theme FoxEcom |
| `notion-kit` | [`plugins/notion-kit`](plugins/notion-kit) | Lưu hội thoại và bài học sửa bug lên Notion thành checklist |
| `theme-map` | [`plugins/theme-map`](plugins/theme-map) | Trang artifact giới thiệu từng theme FoxEcom cho dev |

## Cài

```
/plugin marketplace add phamduc-is/dawn-plugins
/plugin install brief-designer@dawn
/plugin install notion-kit@dawn
/plugin install theme-map@dawn
```

Repo private: người cài cần quyền đọc repo này và máy phải clone được repo private (ví dụ đã `gh auth login`). Tự cập nhật chạy nền với repo private cần biến môi trường `GITHUB_TOKEN` hoặc `GH_TOKEN`; không có thì cập nhật bằng tay:

```
/plugin marketplace update dawn
```

Sau khi cài hoặc cập nhật, mở session mới (hoặc `/reload-plugins`).

## Ra bản mới của một plugin

1. Sửa code trong `plugins/<tên>/`.
2. Tăng `version` trong `plugins/<tên>/.claude-plugin/plugin.json` và ghi vào `CHANGELOG.md` của plugin đó.
3. Commit, push. Người dùng chạy `/plugin marketplace update dawn`.

## Thêm plugin

Tạo `plugins/<tên>/` có `.claude-plugin/plugin.json`, thêm một mục vào `plugins` trong `.claude-plugin/marketplace.json` với `"source": "./plugins/<tên>"`, rồi chạy `claude plugin validate .`.

## Lịch sử

`brief-designer` và `notion-kit` từng là repo riêng; lịch sử commit của chúng được giữ lại khi gom vào đây (`git subtree`).
