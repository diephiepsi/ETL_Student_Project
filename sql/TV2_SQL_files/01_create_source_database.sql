-- TV2 - Tao database NGUON (MySQL 8.0) - 50 giao dich mau (42 hop le + 8 loi co chu dich)
-- Bang nguon mo phong he thong thanh toan "ban": khong rang buoc UNIQUE tren transaction_id,
-- khong CHECK amount, payment_date luu dang chuoi -> cho phep ton tai du lieu loi de kiem thu Transform.
-- Chay lai nhieu lan duoc (DROP TABLE truoc khi tao).
CREATE DATABASE IF NOT EXISTS payment_source
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE payment_source;

DROP TABLE IF EXISTS payment_transactions;

CREATE TABLE payment_transactions (
    row_id           INT          NOT NULL AUTO_INCREMENT,
    transaction_id   VARCHAR(50)  NOT NULL,
    student_id       VARCHAR(50)  NOT NULL,
    amount           DECIMAL(12,2) NOT NULL,
    payment_date     VARCHAR(30)  NOT NULL,
    payment_method   VARCHAR(50)  NULL,
    payment_status   VARCHAR(30)  NOT NULL DEFAULT 'PENDING',
    description      VARCHAR(255) NULL,
    created_at       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (row_id),
    INDEX idx_payment_transaction_id (transaction_id),
    INDEX idx_payment_student_id (student_id)
) ENGINE=InnoDB;

-- 42 giao dich hop le (TXN001-TXN042, trong do co 2 dong can chuan hoa chu hoa/thuong)
-- + 8 giao dich loi o cuoi (xem ghi chu tung dong)
INSERT INTO payment_transactions
(transaction_id, student_id, amount, payment_date, payment_method, payment_status, description)
VALUES
('TXN001', 'SV021', 800000.00, '2026-01-05 16:00:00', 'E_WALLET', 'PAID', 'Hoc phi hoc ky he'),
('TXN002', 'SV038', 2750000.00, '2026-01-07 14:45:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky 1'),
('TXN003', 'SV016', 2000000.00, '2026-01-09 11:00:00', 'CARD', 'PAID', 'Hoc phi hoc ky 1'),
('TXN004', 'SV004', 1000000.00, '2026-01-11 12:45:00', 'CASH', 'PAID', 'Hoc phi hoc ky he'),
('TXN005', 'SV035', 3200000.00, '2026-01-13 09:15:00', 'E_WALLET', 'PAID', 'Hoc phi hoc ky 1'),
('TXN006', 'SV007', 2500000.00, '2026-01-15 15:45:00', 'E_WALLET', 'PAID', 'Hoc phi hoc ky 1'),
('TXN007', 'SV030', 2000000.00, '2026-01-17 10:15:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky 1'),
('TXN008', 'SV037', 2000000.00, '2026-01-20 12:00:00', 'BANK_TRANSFER', 'PENDING', 'Hoc phi hoc ky 1'),
('TXN009', 'SV033', 3200000.00, '2026-01-22 14:00:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky 1'),
('TXN010', 'SV036', 3200000.00, '2026-01-24 17:45:00', 'CARD', 'PAID', 'Hoc phi hoc ky 1'),
('TXN011', 'SV005', 200000.00, '2026-01-25 08:30:00', 'CARD', 'PAID', 'Le phi dich vu'),
('TXN012', 'SV019', 200000.00, '2026-01-28 13:15:00', 'BANK_TRANSFER', 'PAID', 'Le phi dich vu'),
('TXN013', 'SV032', 3200000.00, '2026-01-29 14:45:00', 'CARD', 'PAID', 'Hoc phi hoc ky 1'),
('TXN014', 'SV006', 2000000.00, '2026-01-31 14:30:00', 'CARD', 'PAID', 'Hoc phi hoc ky 1'),
('TXN015', 'sv023', 150000.00, '2026-02-02 09:15:00', 'CASH', 'paid', 'Le phi dich vu'),
('TXN016', 'SV015', 500000.00, '2026-02-04 12:30:00', 'BANK_TRANSFER', 'PAID', 'Le phi dich vu'),
('TXN017', 'SV010', 3200000.00, '2026-02-07 10:00:00', 'CARD', 'PAID', 'Hoc phi hoc ky 1'),
('TXN018', 'SV036', 2000000.00, '2026-02-09 14:00:00', 'CASH', 'PAID', 'Hoc phi hoc ky 1'),
('TXN019', 'SV005', 800000.00, '2026-02-11 17:00:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky he'),
('TXN020', 'SV001', 2750000.00, '2026-02-13 17:00:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky 1'),
('TXN021', 'SV014', 300000.00, '2026-02-15 17:30:00', 'CARD', 'PAID', 'Le phi dich vu'),
('TXN022', 'SV008', 2000000.00, '2026-02-17 15:45:00', 'E_WALLET', 'FAILED', 'Hoc phi hoc ky 1'),
('TXN023', 'SV006', 3200000.00, '2026-02-19 10:00:00', 'CASH', 'PENDING', 'Hoc phi hoc ky 1'),
('TXN024', 'SV034', 2750000.00, '2026-02-21 09:30:00', 'E_WALLET', 'FAILED', 'Hoc phi hoc ky 1'),
('TXN025', 'SV011', 1800000.00, '2026-02-23 11:15:00', 'CASH', 'PAID', 'Hoc phi hoc ky 1'),
('TXN026', 'SV026', 300000.00, '2026-02-25 13:00:00', 'BANK_TRANSFER', 'PAID', 'Le phi dich vu'),
('TXN027', 'SV018', 1800000.00, '2026-02-27 15:30:00', 'E_WALLET', 'PAID', 'Hoc phi hoc ky 1'),
('TXN028', 'SV006', 1800000.00, '2026-03-01 11:45:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky 1'),
('TXN029', 'SV031', 800000.00, '2026-03-02 09:45:00', 'CASH', 'PENDING', 'Hoc phi hoc ky he'),
('TXN030', 'SV031', 800000.00, '2026-03-05 09:45:00', 'CARD', 'pending', 'Hoc phi hoc ky he'),
('TXN031', 'SV026', 500000.00, '2026-03-06 10:00:00', 'CASH', 'PENDING', 'Le phi dich vu'),
('TXN032', 'SV038', 1200000.00, '2026-03-09 13:15:00', 'CASH', 'PAID', 'Hoc phi hoc ky he'),
('TXN033', 'SV002', 2500000.00, '2026-03-10 14:15:00', 'CASH', 'PAID', 'Hoc phi hoc ky 1'),
('TXN034', 'SV002', 3200000.00, '2026-03-13 12:45:00', 'CASH', 'PAID', 'Hoc phi hoc ky 1'),
('TXN035', 'SV004', 800000.00, '2026-03-15 16:15:00', 'CASH', 'PENDING', 'Hoc phi hoc ky he'),
('TXN036', 'SV034', 2000000.00, '2026-03-16 10:15:00', 'CASH', 'PENDING', 'Hoc phi hoc ky 1'),
('TXN037', 'SV031', 500000.00, '2026-03-19 16:45:00', 'BANK_TRANSFER', 'PAID', 'Le phi dich vu'),
('TXN038', 'SV036', 1800000.00, '2026-03-20 16:45:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky 1'),
('TXN039', 'SV005', 2750000.00, '2026-03-22 12:45:00', 'CARD', 'FAILED', 'Hoc phi hoc ky 1'),
('TXN040', 'SV033', 1200000.00, '2026-03-25 16:15:00', 'CARD', 'PAID', 'Hoc phi hoc ky he'),
('TXN041', 'SV009', 2000000.00, '2026-03-26 11:45:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky 1'),
('TXN042', 'SV014', 500000.00, '2026-03-28 13:15:00', 'E_WALLET', 'PENDING', 'Le phi dich vu'),
('TXN010', 'SV005', 2000000.00, '2026-02-20 09:30:00', 'CASH', 'PAID', 'Hoc phi hoc ky 1 (trung ma giao dich)'),
('', 'SV012', 1500000.00, '2026-03-02 10:00:00', 'CARD', 'PAID', 'Thieu ma giao dich'),
('TXN043', 'SV020', -500000.00, '2026-03-05 14:15:00', 'E_WALLET', 'PAID', 'So tien am'),
('TXN044', 'SV999', 2500000.00, '2026-03-08 08:45:00', 'BANK_TRANSFER', 'PAID', 'Sinh vien khong ton tai'),
('TXN045', 'SV056', 1800000.00, '2026-03-12 11:00:00', 'CASH', 'PAID', 'Sinh vien bi loai (thieu ho ten)'),
('TXN046', 'SV058', 3200000.00, '2026-03-15 16:30:00', 'CARD', 'PENDING', 'Sinh vien bi loai (ngay sinh sai)'),
('TXN047', 'SV007', 2000000.00, '31/02/2026 10:00:00', 'BANK_TRANSFER', 'PAID', 'Ngay thanh toan khong ton tai'),
('TXN048', 'SV033', 1200000.00, 'khong_hop_le', 'E_WALLET', 'PENDING', 'Ngay thanh toan sai dinh dang');

-- Kiem tra nhanh nguon
SELECT COUNT(*) AS total_rows FROM payment_transactions;
SELECT transaction_id, COUNT(*) AS row_count
FROM payment_transactions GROUP BY transaction_id HAVING COUNT(*) > 1;   -- TXN010 xuat hien 2 lan
SELECT * FROM payment_transactions WHERE amount < 0;                      -- TXN043
SELECT * FROM payment_transactions ORDER BY row_id;
