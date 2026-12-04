# DỰ ÁN BÀI TẬP LỚN: XÂY DỰNG QUY TRÌNH ETL ĐỒNG BỘ VÀ CHUẨN HÓA DỮ LIỆU

**Học phần:** Nhập môn Tích hợp Hệ thống  
**Chủ đề 02:** Xây dựng quy trình ETL (Extract – Transform – Load) để đồng bộ và chuẩn hóa dữ liệu sinh viên và thanh toán học phí.

---

## 1. Cấu trúc thư mục dự án

```text
ETL_Student_Project/
├── data/
│   └── sinh_vien.csv                    # Dữ liệu nguồn thông tin sinh viên (CSV)
├── python/
│   ├── extract.py                       # Trích xuất dữ liệu từ CSV và MySQL nguồn
│   ├── transform.py                     # Chuẩn hóa, làm sạch, lọc trùng & data mapping
│   ├── load.py                          # Nạp dữ liệu vào Data Warehouse (cơ chế UPSERT)
│   └── main.py                          # Chương trình điều phối luồng chạy ETL chính
├── sql/
│   ├── 01_create_source_database.sql    # Tạo DB nguồn payment_source và dữ liệu giao dịch mẫu
│   ├── 02_create_warehouse_database.sql # Tạo DB đích student_warehouse và các bảng lưu trữ
│   └── 03_test_queries.sql              # Các câu truy vấn kiểm thử, đối soát & log ETL
├── output/
│   ├── extracted_students.csv           # Bản chụp dữ liệu sinh viên ngay sau bước Extract
│   ├── extracted_payments.csv           # Bản chụp dữ liệu giao dịch ngay sau bước Extract
│   ├── clean_students.csv               # Kết quả dữ liệu sinh viên sạch sau bước Transform
│   ├── clean_payments.csv               # Kết quả giao dịch sạch sau bước Transform
│   └── rejected_records.csv             # Nhật ký các bản ghi lỗi/trùng bị loại kèm lý do
└── README.md                            # Tài liệu hướng dẫn cài đặt và vận hành
```

---

## 2. Yêu cầu môi trường & Cài đặt thư viện

### Phần mềm cần có:
- Python 3.8 trở lên
- MySQL Server 8.0 (hoặc XAMPP / MySQL Workbench)

### Cài đặt thư viện Python:
Mở Terminal tại thư mục gốc `ETL_Student_Project/` và chạy lệnh:

```bash
pip install pandas mysql-connector-python
```

### Cấu hình kết nối cơ sở dữ liệu:
Kiểm tra và cập nhật thông tin đăng nhập MySQL (`host`, `user`, `password`) trong file `python/extract.py` (và `python/load.py` nếu tách riêng cấu hình) cho khớp với máy chủ cục bộ.

---

## 3. Quy trình và thứ tự chạy Demo

Thực hiện đúng theo 4 bước tuần tự dưới đây:

### Bước 1: Khởi tạo cơ sở dữ liệu nguồn (`payment_source`)
Chạy file `sql/TV2_SQL_files/01_create_source_database.sql` trên MySQL Server để tạo database nguồn `payment_source`, bảng `payment_transactions` và nạp sẵn các giao dịch mẫu.

### Bước 2: Khởi tạo cơ sở dữ liệu đích (`student_warehouse`)
Chạy file `sql/TV2_SQL_files/02_create_warehouse_database.sql` trên MySQL Server để tạo Data Warehouse `student_warehouse` cùng 4 bảng lưu trữ dữ liệu tổng hợp và nhật ký vận hành. File này chạy lại an toàn: nếu bảng `students` cũ chưa có cột `class_name` thì tự động thêm vào.

### Bước 3: Chạy chương trình Python ETL
Tại cửa sổ Terminal ở thư mục gốc `ETL_Student_Project/`, thực thi lệnh:

```bash
python python/main.py
```

- **Extract:** Đọc dữ liệu từ `data/sinh_vien.csv` và bảng `payment_transactions` trong `payment_source`, lưu bản chụp vào `output/extracted_*.csv`.
- **Transform:** Chuẩn hóa mã sinh viên (`B24DCCC...`), chuẩn hóa ngày tháng về `YYYY-MM-DD`, loại bỏ bản ghi sai định dạng/trùng lặp ra file `output/rejected_records.csv` và xuất dữ liệu sạch ra `output/clean_students.csv`, `output/clean_payments.csv`.
- **Load:** Nạp dữ liệu sạch vào `student_warehouse` bằng cơ chế `INSERT ... ON DUPLICATE KEY UPDATE` (UPSERT).

### Bước 4: Kiểm thử và đối soát dữ liệu
Chạy file `sql/TV2_SQL_files/03_validation_queries.sql` trên MySQL để kiểm tra:
- Dữ liệu tổng hợp trong `student_warehouse`.
- Danh sách bản ghi trùng lặp, bản ghi bị loại và lịch sử chạy ETL.

---

## 4. Kịch bản kiểm chứng tính nhất quán (Idempotency Test)

Để chứng minh quy trình không sinh thêm bản ghi trùng lặp khi vận hành nhiều lần:

1. Chạy lệnh `python python/main.py` lần thứ nhất và ghi nhận tổng số bản ghi trong `student_warehouse`.
2. Tiếp tục chạy lại `python python/main.py` lần thứ hai và lần thứ ba với cùng bộ dữ liệu đầu vào.
3. Chạy lại truy vấn kiểm tra trong `sql/TV2_SQL_files/03_validation_queries.sql`: tổng số bản ghi được giữ nguyên, hệ thống chỉ cập nhật thời gian (`updated_at`) hoặc giá trị mới thay vì tạo thêm dòng trùng.
