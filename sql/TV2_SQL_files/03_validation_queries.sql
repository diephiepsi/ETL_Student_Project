-- TV2 - Cac cau lenh SQL de kiem tra ket qua ETL
USE student_warehouse;

-- 1. Tong quan so luong du lieu
SELECT
  (SELECT COUNT(*) FROM students) AS total_students,
  (SELECT COUNT(*) FROM payments) AS total_payments,
  (SELECT COUNT(*) FROM etl_rejects) AS total_rejected,
  (SELECT COUNT(*) FROM etl_runs) AS total_etl_runs;

-- 2. Kiem tra sinh vien trung khoa (ket qua mong doi: khong co dong)
SELECT student_id, COUNT(*) AS duplicate_count
FROM students
GROUP BY student_id
HAVING COUNT(*) > 1;

-- 3. Kiem tra email trung (email NULL duoc bo qua)
SELECT email, COUNT(*) AS duplicate_count
FROM students
WHERE email IS NOT NULL AND email <> ''
GROUP BY email
HAVING COUNT(*) > 1;

-- 4. Kiem tra payment khong co sinh vien tuong ung (ket qua mong doi: rong)
SELECT p.*
FROM payments p
LEFT JOIN students s ON s.student_id = p.student_id
WHERE s.student_id IS NULL;

-- 5. Kiem tra gia tri thanh toan am (ket qua mong doi: rong)
SELECT *
FROM payments
WHERE amount < 0;

-- 6. Xem lich su cac lan chay ETL
SELECT *
FROM etl_runs
ORDER BY run_id DESC;

-- 7. Xem cac ban ghi bi tu choi va ly do
SELECT *
FROM etl_rejects
ORDER BY rejected_at DESC;

-- 8. Thong ke payment theo trang thai
SELECT payment_status, COUNT(*) AS transaction_count,
       SUM(amount) AS total_amount
FROM payments
GROUP BY payment_status;

-- 9. Tong hoc phi theo sinh vien
SELECT s.student_id, s.full_name,
       COUNT(p.transaction_id) AS payment_count,
       COALESCE(SUM(p.amount), 0) AS total_paid
FROM students s
LEFT JOIN payments p ON p.student_id = s.student_id
GROUP BY s.student_id, s.full_name
ORDER BY s.student_id;

-- 10. Kiem tra chay lai: chay ETL lan 2 khong duoc tao ban ghi payment trung
SELECT transaction_id, COUNT(*) AS row_count
FROM payments
GROUP BY transaction_id
HAVING COUNT(*) > 1;
