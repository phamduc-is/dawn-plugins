# theme-map

Dựng và cập nhật trang artifact "Theme <Tên> Version <x.y.z>" cho các theme FoxEcom.

| Lệnh | Việc |
|---|---|
| `/theme-map:map <theme>` | Dựng trang, hoặc cập nhật trang đã có, giữ nguyên link |
| `/theme-map:map scan` | Cập nhật các theme có version mới so với lần publish trước |

## Dữ liệu

Nằm ngoài plugin, ở `~/Documents/FoxEcom/theme-map/` (đổi bằng biến `THEME_MAP_DATA`): `themes.json` (địa chỉ repo), `styles/` (giao diện từng theme), `content/` (nội dung từng theme), `published.json` (trang đã publish).

Thêm theme: thêm một dòng vào `themes.json`.

### Link demo store

Đầu mỗi trang có thanh "Demo store" với link từng preset. Agent tự tìm trên Theme Store và site FoxEcom. Muốn chỉ định thì khai `demos` cho theme trong `themes.json`, danh sách này được ưu tiên (`[]` là ẩn thanh):

```json
"demos": [{ "name": "Tên preset", "url": "https://dia-chi-demo-store" }]
```

Trang đã publish trước 0.2.0: chạy lại `/theme-map:map <theme>` một lần để có thanh này; `scan` chỉ cập nhật theme có version mới.

## Script

| Script | Việc |
|---|---|
| `scripts/source.py get \| scan \| record` | Fetch, pull khi an toàn, chụp `origin/main`; so version; ghi trang đã publish |
| `scripts/extract.py` | Đọc bản chụp, xuất `data.json`, tự so số file với git |
| `scripts/build.py` | Ghép khung, dữ liệu, nội dung, giao diện; từ chối số gõ tay, tương phản thấp, thiếu khai báo link demo, file bằng chứng không tồn tại |

Cần Python 3.9+ và git. Không cần cài thêm gói nào.
