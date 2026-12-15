# dawn-plugins

Marketplace `dawn`: danh mục plugin Claude Code của Dawn. Repo này chỉ chứa danh mục; code của từng plugin nằm ở repo riêng.

| Plugin | Repo | Việc |
|---|---|---|
| `brief-designer` | [phamduc-is/brief-designer](https://github.com/phamduc-is/brief-designer) | Claude Design review canvas cho brief theme FoxEcom |
| `notion-kit` | [phamduc-is/notion-kit](https://github.com/phamduc-is/notion-kit) (private) | Lưu hội thoại và bài học sửa bug lên Notion thành checklist |

## Cài

```
/plugin marketplace add phamduc-is/dawn-plugins
/plugin install brief-designer@dawn
/plugin install notion-kit@dawn
```

Repo này và `notion-kit` là private: người cài cần quyền đọc cả hai repo, và máy phải clone được repo private (ví dụ đã `gh auth login`). Tự cập nhật chạy nền với repo private cần biến môi trường `GITHUB_TOKEN` hoặc `GH_TOKEN`; không có thì cập nhật bằng tay:

```
/plugin marketplace update dawn
```

Sau khi cài hoặc cập nhật, mở session mới (hoặc `/reload-plugins`).

## Thêm plugin hoặc ra bản mới

- Thêm plugin: thêm một mục vào `plugins` trong `.claude-plugin/marketplace.json`, `source` trỏ tới repo của plugin.
- Ra bản mới: tăng `version` trong `plugin.json` của plugin đó và push repo plugin. Không cần sửa repo này.
