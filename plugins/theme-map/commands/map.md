---
description: Dựng hoặc cập nhật trang artifact giới thiệu một theme FoxEcom (cấu trúc, section, block, snippet, setting, JS, CSS, color scheme, đối chiếu marketing). Ví dụ "/theme-map:map pebble", hoặc "/theme-map:map scan" để cập nhật mọi theme có version mới
argument-hint: <theme> [ghi chú] | scan
---

Yêu cầu của dev (nguyên văn): $ARGUMENTS

Script: `${CLAUDE_PLUGIN_ROOT}/scripts`. Dữ liệu: `~/Documents/FoxEcom/theme-map/`.

**Có tên theme:** gọi sub agent `theme-map:theme-map` bằng Agent tool, prompt gồm yêu cầu nguyên văn và dòng `Script: ${CLAUDE_PLUGIN_ROOT}/scripts`. Không có tên theme thì lấy theme có `repo` trong `themes.json` trùng repo đang mở; không khớp thì hỏi một câu.

**`scan`:** chạy `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/source.py scan`. Chỉ theme có `status: changed` mới gọi agent, lần lượt từng theme, thêm vào prompt dòng `Cập nhật tự động: <version cũ> → <version mới>`. `same` và `no_page` thì bỏ qua. Không có gì đổi thì trả lời một câu rồi dừng. Xong thì gửi một bảng: theme, version cũ → mới, link, lỗi nếu có.

Không truyền `model`: definition của agent đã đặt. Agent trả về mà chưa publish được (nó nêu đường dẫn `out/`), thì chính bạn publish hai file `index.html` và `data.json` trong đó: theme đã có trong `published.json` thì cập nhật đúng slug đó, chưa có thì tạo mới, để riêng tư. Sau đó chạy `source.py record <theme> <workdir> <slug> <url>`.

Khi agent xong, chuyển cho dev: link, version, link demo store, điều bất thường, gợi ý. Agent có câu hỏi thì hỏi dev, rồi gửi câu trả lời cho đúng agent đó bằng SendMessage để nó sửa tiếp. Báo số chỉ lấy từ báo cáo của agent, không tự đếm.
