-- Local Credit Lens demonstration account only. Run as an existing MySQL admin.
-- This does not change the root account or grant global privileges.
CREATE DATABASE IF NOT EXISTS credit_lens CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'credit_lens_app'@'127.0.0.1' IDENTIFIED BY '';
CREATE USER IF NOT EXISTS 'credit_lens_app'@'localhost' IDENTIFIED BY '';
ALTER USER 'credit_lens_app'@'127.0.0.1' IDENTIFIED BY '';
ALTER USER 'credit_lens_app'@'localhost' IDENTIFIED BY '';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES
    ON credit_lens.* TO 'credit_lens_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES
    ON credit_lens.* TO 'credit_lens_app'@'localhost';
