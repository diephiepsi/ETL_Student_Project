-- TV2 - Tao database DICH (Data Warehouse) cho ETL
-- Chay file nay tren MySQL Server.
CREATE DATABASE IF NOT EXISTS student_warehouse
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE student_warehouse;

-- Bang sinh vien sau khi TV1 lam sach/standardize du lieu CSV
CREATE TABLE IF NOT EXISTS students (
    student_id       VARCHAR(50)  NOT NULL,
    full_name        VARCHAR(150) NOT NULL,
    date_of_birth    DATE         NOT NULL,
    gender           VARCHAR(20)  NULL,
    class_name       VARCHAR(30)  NULL,
    email            VARCHAR(150) NULL,
    phone            VARCHAR(30)  NULL,
    address          VARCHAR(255) NULL,
    major            VARCHAR(100) NULL,
    enrollment_date  DATE         NULL,
    source_file      VARCHAR(255) NULL,
    created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                                ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id),
    UNIQUE KEY uq_students_email (email),
    INDEX idx_students_name (full_name),
    INDEX idx_students_major (major),
    INDEX idx_students_class (class_name)
) ENGINE=InnoDB;

-- Neu bang students da ton tai tu truoc (chua co cot class_name) thi tu dong them cot.
-- Chay lai file nay nhieu lan van an toan (chi them khi cot chua co).
SET @has_class := (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'student_warehouse'
                     AND TABLE_NAME = 'students' AND COLUMN_NAME = 'class_name');
SET @ddl := IF(@has_class = 0,
  'ALTER TABLE students ADD COLUMN class_name VARCHAR(30) NULL AFTER gender, ADD INDEX idx_students_class (class_name)',
  'SELECT 1');
PREPARE stmt FROM @ddl;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Bang giao dich hoc phi, lay tu payment_source.payment_transactions
CREATE TABLE IF NOT EXISTS payments (
    transaction_id   VARCHAR(50)   NOT NULL,
    student_id       VARCHAR(50)   NOT NULL,
    amount           DECIMAL(12,2) NOT NULL,
    payment_date     DATETIME      NOT NULL,
    payment_method   VARCHAR(50)   NULL,
    payment_status   VARCHAR(30)   NOT NULL,
    description      VARCHAR(255)  NULL,
    loaded_at        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (transaction_id),
    INDEX idx_payments_student_id (student_id),
    INDEX idx_payments_date (payment_date),
    CONSTRAINT fk_payments_student
      FOREIGN KEY (student_id) REFERENCES students(student_id),
    CONSTRAINT chk_warehouse_payment_amount CHECK (amount >= 0)
) ENGINE=InnoDB;

-- Luu cac dong bi loai bo trong qua trinh Transform
CREATE TABLE IF NOT EXISTS etl_rejects (
    reject_id        BIGINT NOT NULL AUTO_INCREMENT,
    run_id           BIGINT NULL,
    source_name      VARCHAR(100) NOT NULL,
    source_record_id VARCHAR(100) NULL,
    reject_reason    VARCHAR(500) NOT NULL,
    raw_data         JSON NULL,
    rejected_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (reject_id),
    INDEX idx_rejects_run_id (run_id),
    INDEX idx_rejects_source_record (source_record_id)
) ENGINE=InnoDB;

-- Nhat ky moi lan chay ETL, dung de chung minh chay tu 2 lan tro len
CREATE TABLE IF NOT EXISTS etl_runs (
    run_id             BIGINT NOT NULL AUTO_INCREMENT,
    pipeline_name      VARCHAR(100) NOT NULL DEFAULT 'student_payment_etl',
    start_time         DATETIME NOT NULL,
    end_time           DATETIME NULL,
    run_status         VARCHAR(20) NOT NULL DEFAULT 'RUNNING',
    students_read      INT NOT NULL DEFAULT 0,
    students_inserted  INT NOT NULL DEFAULT 0,
    students_updated   INT NOT NULL DEFAULT 0,
    payments_read      INT NOT NULL DEFAULT 0,
    payments_loaded    INT NOT NULL DEFAULT 0,
    records_rejected   INT NOT NULL DEFAULT 0,
    error_message      TEXT NULL,
    PRIMARY KEY (run_id),
    INDEX idx_etl_runs_start_time (start_time),
    INDEX idx_etl_runs_status (run_status)
) ENGINE=InnoDB;

-- Kiem tra cau truc va du lieu dich
SHOW TABLES;
SELECT COUNT(*) AS student_count FROM students;
SELECT COUNT(*) AS payment_count FROM payments;
