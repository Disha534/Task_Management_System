-- ============================================================
-- Task Management System - Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS task_management;
USE task_management;

-- ------------------------------------------------------------
-- Employee table
-- Holds basic employee info. Referenced by task and login.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS employee (
    employee_id     INT AUTO_INCREMENT PRIMARY KEY,
    employee_name   VARCHAR(100) NOT NULL,
    email           VARCHAR(150) UNIQUE,
    department      VARCHAR(100),
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Login table
-- Handles authentication + role (admin/manager vs employee).
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS login (
    login_id        INT AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(50) UNIQUE NOT NULL,
    password_hash   VARCHAR(255) NOT NULL,
    role            ENUM('admin', 'manager', 'employee') NOT NULL DEFAULT 'employee',
    employee_id     INT NULL,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_login_employee
        FOREIGN KEY (employee_id) REFERENCES employee(employee_id)
        ON DELETE SET NULL
);

-- ------------------------------------------------------------
-- Task table
-- task_title is constrained to the values shown in the wireframe
-- dropdown (task1/task2/task3) -- extend as needed.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS task (
    task_id         INT AUTO_INCREMENT PRIMARY KEY,
    employee_id     INT NOT NULL,
    task_title      VARCHAR(100) NOT NULL,
    completed       BOOLEAN NOT NULL DEFAULT FALSE,
    assigned_date   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_task_employee
        FOREIGN KEY (employee_id) REFERENCES employee(employee_id)
        ON DELETE CASCADE
);

-- ------------------------------------------------------------
-- Seed data (for local testing)
-- Default admin password is 'admin123' (bcrypt-hashed at app
-- startup by seed_admin.py -- see backend/seed_admin.py)
-- ------------------------------------------------------------
INSERT INTO employee (employee_name, email, department) VALUES
    ('Asha Rao', 'asha.rao@example.com', 'Engineering'),
    ('Vikram Shah', 'vikram.shah@example.com', 'Sales'),
    ('Priya Menon', 'priya.menon@example.com', 'Support')
ON DUPLICATE KEY UPDATE employee_name = VALUES(employee_name);