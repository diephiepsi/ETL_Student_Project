import pandas as pd
import mysql.connector
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "sinh_vien.csv"
OUTPUT_DIR = BASE_DIR / "output"

SOURCE_DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "16052006",
    "database": "payment_source",
}

WAREHOUSE_DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "16052006",
    "database": "student_warehouse",
}


def extract_csv():
    """Đọc dữ liệu sinh viên từ file CSV."""
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu: {CSV_PATH}")
    df_sv = pd.read_csv(CSV_PATH, dtype=str)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df_sv.to_csv(OUTPUT_DIR / "extracted_students.csv", index=False, encoding="utf-8-sig")
    print(f"[EXTRACT] Đã trích xuất {len(df_sv)} dòng từ {CSV_PATH.name}")
    return df_sv


def extract_mysql_payments():
    """Đọc dữ liệu thanh toán từ MySQL nguồn (payment_source.payment_transactions)."""
    conn = mysql.connector.connect(**SOURCE_DB_CONFIG)
    try:
        query = (
            "SELECT transaction_id, student_id, amount, payment_date, "
            "payment_method, payment_status, description "
            "FROM payment_transactions"
        )
        df_tt = pd.read_sql(query, conn)
    finally:
        conn.close()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df_tt.to_csv(OUTPUT_DIR / "extracted_payments.csv", index=False, encoding="utf-8-sig")
    print(f"[EXTRACT] Đã trích xuất {len(df_tt)} dòng từ payment_source.payment_transactions")
    return df_tt
