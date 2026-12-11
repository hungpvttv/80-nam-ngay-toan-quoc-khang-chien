# 80 năm Ngày Toàn quốc kháng chiến (1946–2026)

Landing page chuyên đề của Báo và Phát thanh, Truyền hình Thanh Hóa.

## Cấu trúc dự án

- `index.html`: trang chủ, metadata SEO và Open Graph.
- `css/style.css`: giao diện Desktop và Mobile.
- `js/main.js`: hiển thị dữ liệu, thống kê và chức năng chia sẻ.
- `data/site.json`: cấu hình SEO, điều hướng, số lượng hiển thị và Footer.
- `data/articles.json`: danh sách bài báo.
- `data/social.json`: danh sách Facebook Reels, YouTube Video/Shorts và TikTok.
- `assets/logo/`: logo chính thức.
- `assets/banners/`: banner Desktop và Mobile.

## Cập nhật nội dung

Dữ liệu bài báo và mạng xã hội hiện được quản lý trong hai tệp JSON. Mỗi mục hỗ trợ tiêu đề, URL, trạng thái hiển thị, ghim và thứ tự. Giao diện Pages CMS sẽ được cấu hình ở bước tiếp theo để người quản trị không phải sửa JSON thủ công.

## Triển khai GitHub Pages

Vào **Settings → Pages**, chọn **Deploy from a branch**, nhánh `main`, thư mục `/(root)`.

## Tài nguyên đang chờ

Đặt các tệp thiết kế chính thức vào đúng đường dẫn:

- `assets/logo/logo-thanh-hoa.png`
- `assets/banners/hero-desktop.webp`
- `assets/banners/hero-mobile.webp`

Không thay đổi nội dung, ngôi sao trên quốc kỳ hoặc hình tượng trong banner gốc.