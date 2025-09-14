# Cấu trúc thư mục dự án

```
HTMLLiveWallpaper/
├── src/                     # Mã nguồn chính
│   ├── __init__.py
│   ├── main.py             # File chính khởi chạy ứng dụng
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
├── docs/                   # Tài liệu dự án
│   ├── README.md          # Hướng dẫn sử dụng
│   ├── requirements.txt   # Danh sách các gói phụ thuộc
│   └── CHANGELOG.md       # Lịch sử thay đổi
│
└── tests/                  # Các file kiểm thử
    └── __init__.py
```

## Hướng dẫn sử dụng

1. Cài đặt các phụ thuộc:
   ```
   pip install -r docs/requirements.txt
   ```

2. Chạy ứng dụng:
   ```
   python src/main.py
   ```

## Mô tả các thư mục

- `src/`: Chứa mã nguồn chính của ứng dụng
- `static/`: Chứa các tài nguyên tĩnh như CSS, JavaScript, hình ảnh
- `templates/`: Chứa các file giao diện người dùng
- `docs/`: Chứa tài liệu hướng dẫn và cấu hình
- `tests/`: Chứa các test case cho ứng dụng
