# 80 năm Ngày Toàn quốc kháng chiến (1946–2026)

Landing page chuyên đề của Báo và Phát thanh, Truyền hình Thanh Hóa.

## Cấu trúc dự án

- `index.html`: trang chủ, metadata SEO và Open Graph.
- `css/style.css`: giao diện Desktop và Mobile.
- `js/main.js`: hiển thị dữ liệu, thống kê, sắp xếp bài và chức năng chia sẻ.
- `data/site.json`: cấu hình logo, banner, SEO, nguồn bài báo, điều hướng và Footer.
- `data/articles.json`: danh sách bài báo được đồng bộ tự động từ chuyên trang.
- `data/social.json`: danh sách link Facebook Reels, YouTube Video/Shorts và TikTok do biên tập viên nhập.
- `scripts/sync_articles.py`: thu thập metadata bài viết từ chuyên trang Báo Thanh Hóa.
- `.github/workflows/sync-articles.yml`: lịch đồng bộ định kỳ và workflow cập nhật thủ công.
- `.pages.yml`: cấu hình quản trị Pages CMS.

## Đồng bộ Báo điện tử

Nguồn: https://baothanhhoa.vn/topic/80-nam-ngay-toan-quoc-khang-chien-t68

GitHub Actions kiểm tra chuyên trang định kỳ 5 phút/lần (theo lịch cron `*/5 * * * *`). GitHub có thể khởi chạy tác vụ muộn hơn lịch dự kiến khi hệ thống quá tải; đây là chu kỳ kiểm tra, không phải cam kết bài mới sẽ xuất hiện chính xác sau 5 phút. Hệ thống chỉ lấy metadata phục vụ danh sách liên kết gồm tiêu đề, URL bài gốc, ngày xuất bản và ảnh thumbnail; không sao chép nội dung bài báo.

Trong Pages CMS:
- Mục **Cấu hình trang → Nguồn Báo điện tử tự động**: thay đổi URL nguồn hoặc tắt/bật đồng bộ định kỳ.
- Nút **Cập nhật bài báo ngay**: yêu cầu hệ thống đồng bộ ngay.
- Mục **Báo điện tử – Tin tự động**: điều chỉnh Hiển thị, Ghim lên đầu và Thứ tự ưu tiên. Metadata lấy từ nguồn được khóa chỉ đọc.
- Các thiết lập biên tập (ẩn/hiện, ghim, thứ tự) được giữ lại qua các lần đồng bộ.

Bài ghim được ưu tiên trước; sau đó sắp xếp theo thứ tự ưu tiên và ngày xuất bản mới nhất. Bài đầu tiên được trình bày ở dạng card nổi bật.

## Mạng xã hội

Biên tập viên thêm video tại **Pages CMS → Mạng xã hội → Add item**. Mỗi mục gồm tiêu đề, đường dẫn video gốc, nền tảng, ảnh đại diện (không bắt buộc) và mô tả ngắn (không bắt buộc). Hỗ trợ YouTube Video, YouTube Shorts, Facebook Reels và TikTok Video. Với YouTube, hệ thống tự lấy ảnh xem trước nếu không tải ảnh riêng; với Facebook và TikTok, nên tải ảnh đại diện lên. Mỗi video có thể ẩn/hiện, ghim ưu tiên và sắp xếp. Trên landing page, video hiển thị dạng thẻ ảnh 16:9 có nút phát; khi bấm sẽ mở video gốc trên nền tảng tương ứng.

## Triển khai GitHub Pages

Vào **Settings → Pages**, chọn **Deploy from a branch**, nhánh `main`, thư mục `/(root)`.

## Tài nguyên thiết kế

- Logo chính thức: đường dẫn được cấu hình trong `data/site.json`.
- Banner Desktop: `assets/banners/hero-desktop.webp`.
- Banner Mobile: `assets/banners/hero-mobile.webp`.

Không thay đổi nội dung, ngôi sao trên quốc kỳ hoặc hình tượng trong banner gốc.
