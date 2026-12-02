import mysql.connector
from extract import DB_CONFIG

def load_to_warehouse(df_students, df_payments):
    """Nạp dữ liệu sạch vào DB tổng hợp với chính sách UPSERT (chống trùng khi chạy lại)"""
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # 1. Nạp bảng tổng hợp sinh viên (Khóa chính: ma_sv)
    sql_sv = """
        INSERT INTO kho_sinh_vien_tong_hop (ma_sv, ho_ten, ngay_sinh, email, tong_hoc_phi_da_dong)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            ho_ten = VALUES(ho_ten),
            ngay_sinh = VALUES(ngay_sinh),
            email = VALUES(email),
            tong_hoc_phi_da_dong = VALUES(tong_hoc_phi_da_dong),
            ngay_cap_nhat = CURRENT_TIMESTAMP
    """
    sv_records = [
        (r["ma_sv"], r["ho_ten"], r["ngay_sinh"], r["email"], float(r["tong_hoc_phi_da_dong"]))
        for _, r in df_students.iterrows()
    ]
    if sv_records:
        cursor.executemany(sql_sv, sv_records)

    # 2. Nạp bảng chi tiết thanh toán sạch (Khóa chính: ma_giao_dich)
    sql_tt = """
        INSERT INTO kho_thanh_toan_sach (ma_giao_dich, ma_sv, so_tien, ngay_thanh_toan, trang_thai)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            so_tien = VALUES(so_tien),
            ngay_thanh_toan = VALUES(ngay_thanh_toan),
            trang_thai = VALUES(trang_thai)
    """
    tt_records = [
        (r["ma_giao_dich"], r["ma_sv"], float(r["so_tien"]), r["ngay_thanh_toan"], r["trang_thai"])
        for _, r in df_payments.iterrows()
    ]
    if tt_records:
        cursor.executemany(sql_tt, tt_records)

    conn.commit()
    print(f"[LOAD] Đã nạp/cập nhật {len(sv_records)} sinh viên và {len(tt_records)} giao dịch vào MySQL.")
    cursor.close()
    conn.close()