from extract import extract_csv, extract_mysql_payments
from transform import transform_data
from load import load_to_warehouse


def run_etl():
    print("=== BẮT ĐẦU QUY TRÌNH ETL ĐỒNG BỘ DỮ LIỆU SINH VIÊN ===")

    # Bước 1: Extract
    df_sv_raw = extract_csv()
    df_tt_raw = extract_mysql_payments()

    # Bước 2: Transform
    df_students_clean, df_payments_clean, df_rejects = transform_data(
        df_sv_raw, df_tt_raw
    )

    # Bước 3: Load
    load_to_warehouse(
        df_students_clean,
        df_payments_clean,
        df_rejects,
        students_read=len(df_sv_raw),
        payments_read=len(df_tt_raw),
    )

    print("=== HOÀN TẤT QUY TRÌNH ETL ===")


if __name__ == "__main__":
    run_etl()
