-- TV2 - Tao database NGUON (MySQL 8.0)
-- Chay file nay tren MySQL Server.
CREATE DATABASE IF NOT EXISTS payment_source
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE payment_source;

CREATE TABLE IF NOT EXISTS payment_transactions (
    transaction_id   VARCHAR(50)  NOT NULL,
    student_id       VARCHAR(50)  NOT NULL,
    amount           DECIMAL(12,2) NOT NULL,
    payment_date     DATETIME     NOT NULL,
    payment_method   VARCHAR(50)  NULL,
    payment_status   VARCHAR(30)  NOT NULL DEFAULT 'PENDING',
    description      VARCHAR(255) NULL,
    created_at       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (transaction_id),
    INDEX idx_payment_student_id (student_id),
    INDEX idx_payment_date (payment_date),
    CONSTRAINT chk_payment_amount CHECK (amount >= 0)
) ENGINE=InnoDB;

-- Du lieu mau de TV1 co the thu nghiem Extract tu MySQL.
INSERT INTO payment_transactions
(transaction_id, student_id, amount, payment_date, payment_method, payment_status, description)
VALUES
('TXN001', 'SV001', 2500000.00, '2026-01-10 09:00:00', 'BANK_TRANSFER', 'PAID', 'Hoc phi hoc ky 1'),
('TXN002', 'SV002', 1800000.00, '2026-01-11 10:30:00', 'CASH', 'PAID', 'Hoc phi hoc ky 1'),
('TXN003', 'SV001', 500000.00,  '2026-01-15 14:00:00', 'E_WALLET', 'PENDING', 'Le phi dich vu');

-- Kiem tra nhanh nguon
SELECT * FROM payment_transactions ORDER BY payment_date;
