import json
import re
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"


def _get_col(row, *candidates):
    """Lấy giá trị đầu tiên tồn tại và không rỗng trong danh sách tên cột ứng viên."""
    for col in candidates:
        if col in row and not pd.isna(row[col]):
            val = str(row[col]).strip()
            if val != "" and val.lower() != "nan":
                return val
    return None


def chuan_hoa_ngay(val, with_time=False):
    """Chuẩn hóa nhiều định dạng ngày về YYYY-MM-DD (hoặc YYYY-MM-DD HH:MM:SS)."""
    if val is None or pd.isna(val) or str(val).strip() == "":
        return None
    s = str(val).strip()
    # Chuỗi dạng năm-trước (YYYY-MM-DD...) phải parse theo ISO; nếu để dayfirst=True
    # pandas có thể hoán đổi ngày/tháng (vd 2026-03-05 -> 2026-05-03).
    if re.match(r"^\d{4}-\d{1,2}-\d{1,2}", s):
        dt = pd.to_datetime(s, dayfirst=False, errors="coerce")
    else:
        dt = pd.to_datetime(s, dayfirst=True, errors="coerce")
    if pd.isna(dt):
        return None
    return dt.strftime("%Y-%m-%d %H:%M:%S" if with_time else "%Y-%m-%d")


MA_SV_PATTERN = re.compile(r"^(SV\d{3,}|B\d{2}DC[A-Z]{2}\d{3,})$")


def chuan_hoa_ma_sv(val):
    """Chuẩn hóa mã sinh viên: bỏ khoảng trắng/gạch nối/gạch dưới, viết hoa.
    Chấp nhận dạng SV001 (dữ liệu mẫu) hoặc B24DCCN001 (mã PTIT)."""
    if val is None:
        return ""
    return re.sub(r"[\s\-_]+", "", str(val)).upper()


def _make_reject(source_name, record_id, reason, row):
    raw_dict = {
        k: (None if pd.isna(v) else str(v))
        for k, v in row.to_dict().items()
    }
    return {
        "source_name": source_name,
        "source_record_id": record_id,
        "reject_reason": reason,
        "raw_data": json.dumps(raw_dict, ensure_ascii=False),
    }


def transform_data(df_sv: pd.DataFrame, df_tt: pd.DataFrame):
    """Làm sạch, chuẩn hóa và ánh xạ dữ liệu khớp với schema của student_warehouse."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rejected_list = []
    valid_students = []
    seen_student_ids = set()
    seen_emails = set()

    # 1. Làm sạch & ánh xạ bảng students
    for idx, row in df_sv.iterrows():
        raw_id = _get_col(row, "student_id", "ma_sv")
        raw_name = _get_col(row, "full_name", "ho_ten")
        student_id = chuan_hoa_ma_sv(raw_id)
        full_name = " ".join(raw_name.split()).title() if raw_name else ""

        if not student_id or not full_name:
            rejected_list.append(
                _make_reject(
                    "sinh_vien.csv",
                    student_id or f"ROW_{idx + 2}",
                    "Thiếu student_id (ma_sv) hoặc full_name (ho_ten)",
                    row,
                )
            )
            continue

        if not MA_SV_PATTERN.match(student_id):
            rejected_list.append(
                _make_reject(
                    "sinh_vien.csv",
                    student_id,
                    "Mã sinh viên sai định dạng (cần SV### hoặc B##DC##...)",
                    row,
                )
            )
            continue

        if student_id in seen_student_ids:
            rejected_list.append(
                _make_reject(
                    "sinh_vien.csv",
                    student_id,
                    "Trùng lặp student_id (Duplicate)",
                    row,
                )
            )
            continue

        raw_dob = _get_col(row, "date_of_birth", "ngay_sinh")
        dob = chuan_hoa_ngay(raw_dob)
        if not raw_dob:
            rejected_list.append(
                _make_reject("sinh_vien.csv", student_id, "Thiếu ngày sinh", row)
            )
            continue
        if not dob:
            rejected_list.append(
                _make_reject(
                    "sinh_vien.csv",
                    student_id,
                    f"Sai định dạng ngày sinh: {raw_dob}",
                    row,
                )
            )
            continue

        raw_email = _get_col(row, "email")
        email = raw_email.lower() if raw_email else None
        if email:
            if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
                rejected_list.append(
                    _make_reject(
                        "sinh_vien.csv",
                        student_id,
                        f"Email không hợp lệ: {email}",
                        row,
                    )
                )
                continue
            if email in seen_emails:
                rejected_list.append(
                    _make_reject(
                        "sinh_vien.csv",
                        student_id,
                        f"Trùng lặp email: {email}",
                        row,
                    )
                )
                continue
            seen_emails.add(email)

        raw_enroll = _get_col(row, "enrollment_date", "ngay_nhap_hoc")
        enrollment_date = chuan_hoa_ngay(raw_enroll)

        seen_student_ids.add(student_id)
        valid_students.append(
            {
                "student_id": student_id,
                "full_name": full_name,
                "date_of_birth": dob,
                "gender": _get_col(row, "gender", "gioi_tinh"),
                "class_name": (_get_col(row, "class_name", "lop") or "").upper() or None,
                "email": email,
                "phone": _get_col(row, "phone", "so_dien_thoai", "sdt"),
                "address": _get_col(row, "address", "dia_chi"),
                "major": _get_col(row, "major", "nganh_hoc", "nganh"),
                "enrollment_date": enrollment_date,
                "source_file": "sinh_vien.csv",
            }
        )

    df_clean_sv = pd.DataFrame(valid_students)

    # 2. Làm sạch & ánh xạ bảng payments từ payment_source.payment_transactions
    valid_payments = []
    seen_tx_ids = set()
    for idx, row in df_tt.iterrows():
        tx_id = (_get_col(row, "transaction_id", "ma_giao_dich") or "").upper()
        student_id = chuan_hoa_ma_sv(_get_col(row, "student_id", "ma_sv"))
        payment_date = chuan_hoa_ngay(
            _get_col(row, "payment_date", "ngay_thanh_toan"), with_time=True
        )

        try:
            amount = float(_get_col(row, "amount", "so_tien") or -1)
        except (ValueError, TypeError):
            amount = -1

        if not tx_id or tx_id in seen_tx_ids:
            rejected_list.append(
                _make_reject(
                    "payment_transactions",
                    tx_id or f"DB_ROW_{idx + 1}",
                    "Thiếu hoặc trùng transaction_id",
                    row,
                )
            )
            continue

        if amount < 0 or not payment_date:
            rejected_list.append(
                _make_reject(
                    "payment_transactions",
                    tx_id,
                    "Số tiền < 0 hoặc sai payment_date",
                    row,
                )
            )
            continue

        if student_id not in seen_student_ids:
            rejected_list.append(
                _make_reject(
                    "payment_transactions",
                    tx_id,
                    f"Không tìm thấy sinh viên hợp lệ có student_id={student_id}",
                    row,
                )
            )
            continue

        seen_tx_ids.add(tx_id)
        valid_payments.append(
            {
                "transaction_id": tx_id,
                "student_id": student_id,
                "amount": round(amount, 2),
                "payment_date": payment_date,
                "payment_method": _get_col(row, "payment_method", "phuong_thuc"),
                "payment_status": (
                    _get_col(row, "payment_status", "trang_thai") or "COMPLETED"
                ).upper(),
                "description": _get_col(row, "description", "mo_ta"),
            }
        )

    df_clean_tt = pd.DataFrame(valid_payments)
    df_rejected = pd.DataFrame(
        rejected_list,
        columns=["source_name", "source_record_id", "reject_reason", "raw_data"],
    )

    # Xuất kết quả trung gian ra thư mục output/
    df_clean_sv.to_csv(OUTPUT_DIR / "clean_students.csv", index=False, encoding="utf-8-sig")
    df_clean_tt.to_csv(OUTPUT_DIR / "clean_payments.csv", index=False, encoding="utf-8-sig")
    df_rejected.to_csv(OUTPUT_DIR / "rejected_records.csv", index=False, encoding="utf-8-sig")

    print(
        f"[TRANSFORM] Hợp lệ: {len(df_clean_sv)} sinh viên, {len(df_clean_tt)} giao dịch."
    )
    print(
        f"[TRANSFORM] Đã loại bỏ: {len(df_rejected)} bản ghi lỗi/trùng (lưu tại output/rejected_records.csv)"
    )

    return df_clean_sv, df_clean_tt, df_rejected
