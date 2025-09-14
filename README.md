# HTML Live Wallpaper

Một ứng dụng hình nền động sử dụng HTML/CSS/JavaScript và PyQt5 để tạo hiệu ứng hình nền sống động trên desktop.

## Tính năng chính

- Hiển thị đồng hồ thời gian thực
- Hiển thị thông tin thời tiết (giả lập)
- Hiệu ứng nền động với particles
- Giao diện trong suốt, đẹp mắt
- Tùy chỉnh dễ dàng

## Yêu cầu hệ thống

- Python 3.7+
- Hệ điều hành Windows (hỗ trợ tốt nhất)
- Các thư viện Python (xem `requirements.txt`)

## Cài đặt

1. Sao chép repository:
   ```bash
   git clone [repository-url]
   cd HTMLLiveWallpaper
   ```

2. Cài đặt các thư viện cần thiết:
   ```bash
   pip install -r requirements.txt
   ```

## Cách sử dụng

Chạy ứng dụng bằng lệnh:
```bash
python src/main.py
```

## Cấu trúc thư mục

```
HTMLLiveWallpaper/
├── src/                     # Mã nguồn Python
│   ├── __init__.py
│   ├── main.py             # Khởi chạy ứng dụng
│   └── core/               # Các module chính
│       ├── __init__.py
│       └── wallpaper.py    # Lớp chính của ứng dụng
│
├── static/                 # Tài nguyên tĩnh
│   ├── css/               # File CSS
│   ├── js/                # File JavaScript
│   └── images/            # Hình ảnh
│
├── templates/              # Các file HTML
│   └── index.html         # Giao diện chính
│
└── docs/                   # Tài liệu dự án
    └── project_structure.md
```

## Tùy chỉnh

- Để thay đổi giao diện, chỉnh sửa các file trong thư mục `templates/` và `static/`
- Để thêm tính năng mới, chỉnh sửa file `src/core/wallpaper.py`

## Giấy phép

Dự án này được phân phối theo giấy phép MIT. Xem file `LICENSE` để biết thêm chi tiết.
