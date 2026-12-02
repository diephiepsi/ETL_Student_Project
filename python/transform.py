import pandas as pd
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"

def chuan_hoa_ngay(val):
    """Chuyển đổi nhiều định dạng ngày (dd/mm/yyyy, dd-mm-yyyy, yyyy/mm/dd) về YYYY-MM-DD"""
    if pd.isna(val) or str(val).strip() == "":
        return None
    s = str(val).strip()
    dt = pd.to_datetime(s, dayfirst=True, errors="coerce")
    if pd.isna(dt):
        return None
    return dt.strftime("%Y-%m-%d")

def transform_data(df_sv: pd.DataFrame, df_tt: pd.DataFrame):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rejected_list = []
    valid_students = []
    seen_ma_sv = set()

    # 1. Làm sạch & kiểm tra bảng Sinh Viên
    for idx, row in df_sv.iterrows():
        raw_ma_sv = "" if pd.isna(row.get("ma_sv")) else str(row.get("ma_sv")).strip().upper()
        raw_ho_ten = "" if pd.isna(row.get("ho_ten")) else " ".join(str(row.get("ho_ten")).split()).title()
        raw_ngay_sinh = row.get("ngay_sinh")
        raw_email = "" if pd.isna(row.get("email")) else str(row.get("email")).strip().lower()

        # Kiểm tra thiếu khóa định danh hoặc họ tên
        if not raw_ma_sv or not raw_ho_ten:
            rejected_list.append({
                "nguon": "sinh_vien.csv",
                "ma_dinh_danh": raw_ma_sv or f"ROW_{idx+2}",
                "du_lieu_goc": str(row.to_dict()),
                "ly_do_loai": "Thiếu mã sinh viên hoặc họ tên"
            })
            continue

        # Kiểm tra định dạng mã SV (ví dụ: B24DCCC001)
        if not re.match(r"^[A-Z0-9]{6,15}$", raw_ma_sv):
            rejected_list.append({
                "nguon": "sinh_vien.csv",
                "ma_dinh_danh": raw_ma_sv,
                "du_lieu_goc": str(row.to_dict()),
                "ly_do_loai": "Mã sinh viên chứa ký tự đặc biệt hoặc sai độ dài"
            })
            continue

        # Kiểm tra trùng lặp mã sinh viên trong cùng nguồn
        if raw_ma_sv in seen_ma_sv:
            rejected_list.append({
                "nguon": "sinh_vien.csv",
                "ma_dinh_danh": raw_ma_sv,
                "du_lieu_goc": str(row.to_dict()),
                "ly_do_loai": "Trùng lặp mã sinh viên (Duplicate)"
            })
            continue

        # Chuẩn hóa ngày sinh
        ngay_sinh_chuan = chuan_hoa_ngay(raw_ngay_sinh)
        if not ngay_sinh_chuan:
            rejected_list.append({
                "nguon": "sinh_vien.csv",
                "ma_dinh_danh": raw_ma_sv,
                "du_lieu_goc": str(row.to_dict()),
                "ly_do_loai": f"Sai định dạng ngày sinh: {raw_ngay_sinh}"
            })
            continue

        # Kiểm tra email hợp lệ cơ bản
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", raw_email):
            rejected_list.append({
                "nguon": "sinh_vien.csv",
                "ma_dinh_danh": raw_ma_sv,
                "du_lieu_goc": str(row.to_dict()),
                "ly_do_loai": f"Email không hợp lệ: {raw_email}"
            })
            continue

        seen_ma_sv.add(raw_ma_sv)
        valid_students.append({
            "ma_sv": raw_ma_sv,
            "ho_ten": raw_ho_ten,
            "ngay_sinh": ngay_sinh_chuan,
            "email": raw_email
        })

    df_clean_sv = pd.DataFrame(valid_students)

    # 2. Làm sạch bảng Thanh Toán từ MySQL
    valid_payments = []
    seen_gd = set()
    for idx, row in df_tt.iterrows():
        ma_gd = str(row.get("ma_giao_dich", "")).strip().upper()
        ma_sv = str(row.get("ma_sv", "")).strip().upper()
        ngay_tt = chuan_hoa_ngay(row.get("ngay_thanh_toan"))

        try:
            so_tien = float(row.get("so_tien", 0))
        except (ValueError, TypeError):
            so_tien = -1

        if not ma_gd or ma_gd in seen_gd:
            rejected_list.append({
                "nguon": "nguon_thanh_toan",
                "ma_dinh_danh": ma_gd or f"DB_ROW_{idx+1}",
                "du_lieu_goc": str(row.to_dict()),
                "ly_do_loai": "Thiếu hoặc trùng mã giao dịch"
            })
            continue

        if so_tien <= 0 or not ngay_tt:
            rejected_list.append({
                "nguon": "nguon_thanh_toan",
                "ma_dinh_danh": ma_gd,
                "du_lieu_goc": str(row.to_dict()),
                "ly_do_loai": "Số tiền <= 0 hoặc sai ngày thanh toán"
            })
            continue

        if ma_sv not in seen_ma_sv:
            rejected_list.append({
                "nguon": "nguon_thanh_toan",
                "ma_dinh_danh": ma_gd,
                "du_lieu_goc": str(row.to_dict()),
                "ly_do_loai": f"Không tìm thấy sinh viên hợp lệ có mã {ma_sv}"
            })
            continue

        seen_gd.add(ma_gd)
        valid_payments.append({
            "ma_giao_dich": ma_gd,
            "ma_sv": ma_sv,
            "so_tien": so_tien,
            "ngay_thanh_toan": ngay_tt,
            "trang_thai": str(row.get("trang_thai", "DA_THANH_TOAN")).strip().upper()
        })

    df_clean_tt = pd.DataFrame(valid_payments)

    # 3. Data Mapping: Tổng hợp thông tin sinh viên + tổng học phí đã đóng để xuất clean_students.csv
    if not df_clean_tt.empty:
        tong_tien_df = df_clean_tt.groupby("ma_sv", as_index=False)["so_tien"].sum()
        tong_tien_df.rename(columns={"so_tien": "tong_hoc_phi_da_dong"}, inplace=True)
        df_merged = pd.merge(df_clean_sv, tong_tien_df, on="ma_sv", how="left")
        df_merged["tong_hoc_phi_da_dong"] = df_merged["tong_hoc_phi_da_dong"].fillna(0)
    else:
        df_merged = df_clean_sv.copy()
        df_merged["tong_hoc_phi_da_dong"] = 0

    df_rejected = pd.DataFrame(rejected_list)

    # Lưu kết quả trung gian ra thư mục output/
    df_merged.to_csv(OUTPUT_DIR / "clean_students.csv", index=False, encoding="utf-8-sig")
    df_rejected.to_csv(OUTPUT_DIR / "rejected_records.csv", index=False, encoding="utf-8-sig")

    print(f"[TRANSFORM] Hợp lệ: {len(df_merged)} sinh viên, {len(df_clean_tt)} giao dịch.")
    print(f"[TRANSFORM] Đã loại bỏ: {len(df_rejected)} bản ghi lỗi/trùng (lưu tại output/rejected_records.csv)")

    return df_merged, df_clean_tt