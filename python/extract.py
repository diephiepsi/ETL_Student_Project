import pandas as pd
import mysql.connector
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "sinh_vien.csv"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "diep12345",  # Điền mật khẩu MySQL của nhóm bạn vào đây
    "database": "etl_student_db"
}

def extract_csv():
    """Đọc dữ liệu sinh viên từ file CSV"""
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu: {CSV_PATH}")
    df_sv = pd.read_csv(CSV_PATH, dtype=str)
    print(f"[EXTRACT] Đã trích xuất {len(df_sv)} dòng từ sinh_vien.csv")
    return df_sv

def extract_mysql_payments():
    """Đọc dữ liệu thanh toán từ MySQL nguồn"""
    conn = mysql.connector.connect(**DB_CONFIG)
    query = "SELECT ma_giao_dich, ma_sv, so_tien, ngay_thanh_toan, trang_thai FROM nguon_thanh_toan"
    df_tt = pd.read_sql(query, conn)
    conn.close()
    print(f"[EXTRACT] Đã trích xuất {len(df_tt)} dòng từ bảng nguon_thanh_toan (MySQL)")
    return df_tt