from datetime import datetime
import pandas as pd
import mysql.connector
from extract import WAREHOUSE_DB_CONFIG


def _clean_val(val):
    """Chuyển NaN/NaT/pd.NA sang None để MySQL hiểu là NULL."""
    if val is None or pd.isna(val):
        return None
    return val


def load_to_warehouse(
    df_students,
    df_payments,
    df_rejects,
    students_read=0,
    payments_read=0,
):
    """Nạp dữ liệu sạch vào student_warehouse (UPSERT) và ghi nhật ký etl_runs / etl_rejects."""
    conn = mysql.connector.connect(**WAREHOUSE_DB_CONFIG)
    cursor = conn.cursor()

    start_time = datetime.now()
    cursor.execute(
        """
        INSERT INTO etl_runs (
            pipeline_name, start_time, run_status,
            students_read, payments_read
        )
        VALUES (%s, %s, %s, %s, %s)
        """,
        ("student_payment_etl", start_time, "RUNNING", students_read, payments_read),
    )
    run_id = cursor.lastrowid
    conn.commit()

    try:
        # 1. UPSERT bảng students
        sql_students = """
            INSERT INTO students (
                student_id, full_name, date_of_birth, gender, class_name,
                email, phone, address, major, enrollment_date, source_file
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                full_name = VALUES(full_name),
                date_of_birth = VALUES(date_of_birth),
                gender = VALUES(gender),
                class_name = VALUES(class_name),
                email = VALUES(email),
                phone = VALUES(phone),
                address = VALUES(address),
                major = VALUES(major),
                enrollment_date = VALUES(enrollment_date),
                source_file = VALUES(source_file),
                updated_at = CURRENT_TIMESTAMP
        """
        student_records = [
            tuple(
                _clean_val(r[col])
                for col in (
                    "student_id",
                    "full_name",
                    "date_of_birth",
                    "gender",
                    "class_name",
                    "email",
                    "phone",
                    "address",
                    "major",
                    "enrollment_date",
                    "source_file",
                )
            )
            for _, r in df_students.iterrows()
        ]
        if student_records:
            cursor.executemany(sql_students, student_records)

        # 2. UPSERT bảng payments
        sql_payments = """
            INSERT INTO payments (
                transaction_id, student_id, amount, payment_date,
                payment_method, payment_status, description
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                student_id = VALUES(student_id),
                amount = VALUES(amount),
                payment_date = VALUES(payment_date),
                payment_method = VALUES(payment_method),
                payment_status = VALUES(payment_status),
                description = VALUES(description)
        """
        payment_records = [
            (
                _clean_val(r["transaction_id"]),
                _clean_val(r["student_id"]),
                float(r["amount"]),
                _clean_val(r["payment_date"]),
                _clean_val(r["payment_method"]),
                _clean_val(r["payment_status"]),
                _clean_val(r["description"]),
            )
            for _, r in df_payments.iterrows()
        ]
        if payment_records:
            cursor.executemany(sql_payments, payment_records)

        # 3. Ghi bảng etl_rejects
        sql_rejects = """
            INSERT INTO etl_rejects (
                run_id, source_name, source_record_id, reject_reason, raw_data
            )
            VALUES (%s, %s, %s, %s, %s)
        """
        reject_records = [
            (
                run_id,
                _clean_val(r["source_name"]),
                _clean_val(r["source_record_id"]),
                _clean_val(r["reject_reason"]),
                _clean_val(r["raw_data"]),
            )
            for _, r in df_rejects.iterrows()
        ]
        if reject_records:
            cursor.executemany(sql_rejects, reject_records)

        # 4. Cập nhật kết quả vào etl_runs
        cursor.execute(
            """
            UPDATE etl_runs
            SET end_time = %s,
                run_status = %s,
                students_inserted = %s,
                payments_loaded = %s,
                records_rejected = %s
            WHERE run_id = %s
            """,
            (
                datetime.now(),
                "SUCCESS",
                len(student_records),
                len(payment_records),
                len(reject_records),
                run_id,
            ),
        )
        conn.commit()
        print(
            f"[LOAD] Run #{run_id} thành công: "
            f"{len(student_records)} sinh viên, {len(payment_records)} giao dịch, "
            f"{len(reject_records)} bản ghi loại bỏ."
        )
    except Exception as exc:
        conn.rollback()
        cursor.execute(
            """
            UPDATE etl_runs
            SET end_time = %s, run_status = %s, error_message = %s
            WHERE run_id = %s
            """,
            (datetime.now(), "FAILED", str(exc), run_id),
        )
        conn.commit()
        raise
    finally:
        cursor.close()
        conn.close()
