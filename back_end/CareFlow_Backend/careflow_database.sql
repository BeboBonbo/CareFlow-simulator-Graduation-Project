--CareFlow Database Schema - SQL Server (T-SQL) - FIXED VERSION
-- ================================================================

-- ================================================================
-- DROP TABLES in correct order (respecting Foreign Keys)
-- ================================================================
IF OBJECT_ID('dbo.audit_logs',          'U') IS NOT NULL DROP TABLE dbo.audit_logs;
IF OBJECT_ID('dbo.system_pulse',        'U') IS NOT NULL DROP TABLE dbo.system_pulse;
IF OBJECT_ID('dbo.payments',            'U') IS NOT NULL DROP TABLE dbo.payments;
IF OBJECT_ID('dbo.subscriptions',       'U') IS NOT NULL DROP TABLE dbo.subscriptions;
IF OBJECT_ID('dbo.notifications',       'U') IS NOT NULL DROP TABLE dbo.notifications;
IF OBJECT_ID('dbo.performance_reports', 'U') IS NOT NULL DROP TABLE dbo.performance_reports;
IF OBJECT_ID('dbo.simulation_results',  'U') IS NOT NULL DROP TABLE dbo.simulation_results;
IF OBJECT_ID('dbo.simulation_sessions', 'U') IS NOT NULL DROP TABLE dbo.simulation_sessions;
IF OBJECT_ID('dbo.simulations',         'U') IS NOT NULL DROP TABLE dbo.simulations;
IF OBJECT_ID('dbo.enrollments',         'U') IS NOT NULL DROP TABLE dbo.enrollments;
IF OBJECT_ID('dbo.quiz_questions',      'U') IS NOT NULL DROP TABLE dbo.quiz_questions;
IF OBJECT_ID('dbo.quizzes',             'U') IS NOT NULL DROP TABLE dbo.quizzes;
IF OBJECT_ID('dbo.lessons',             'U') IS NOT NULL DROP TABLE dbo.lessons;
IF OBJECT_ID('dbo.cohorts',             'U') IS NOT NULL DROP TABLE dbo.cohorts;
IF OBJECT_ID('dbo.courses',             'U') IS NOT NULL DROP TABLE dbo.courses;
IF OBJECT_ID('dbo.equipment',           'U') IS NOT NULL DROP TABLE dbo.equipment;
IF OBJECT_ID('dbo.departments',         'U') IS NOT NULL DROP TABLE dbo.departments;
IF OBJECT_ID('dbo.users',               'U') IS NOT NULL DROP TABLE dbo.users;
GO

-- ================================================================
-- 1. USERS

CREATE TABLE dbo.users (
    id            INT           IDENTITY(1,1) PRIMARY KEY,
    name          NVARCHAR(100) NOT NULL,
    email         NVARCHAR(120) NOT NULL UNIQUE,
    password_hash NVARCHAR(255) NOT NULL,
    phone         NVARCHAR(20),
    role          NVARCHAR(20)  NOT NULL DEFAULT 'student'
                  CONSTRAINT chk_users_role CHECK (role IN ('admin','instructor','student','doctor','patient')),
    is_active     BIT           NOT NULL DEFAULT 1,
    avatar_url    NVARCHAR(255),
    last_login    DATETIME,
    created_at    DATETIME      DEFAULT GETDATE()
);
CREATE INDEX idx_users_email ON dbo.users(email);
CREATE INDEX idx_users_role  ON dbo.users(role);
GO

-- ================================================================
-- 2. DEPARTMENTS
-- ================================================================
CREATE TABLE dbo.departments (
    id          INT            IDENTITY(1,1) PRIMARY KEY,
    name        NVARCHAR(100)  NOT NULL UNIQUE,
    description NVARCHAR(MAX),
    head_id     INT            REFERENCES dbo.users(id) ON DELETE SET NULL,
    is_active   BIT            NOT NULL DEFAULT 1,
    created_at  DATETIME       DEFAULT GETDATE()
);
GO

-- ================================================================
-- 3. EQUIPMENT
-- ================================================================
CREATE TABLE dbo.equipment (
    id            INT           IDENTITY(1,1) PRIMARY KEY,
    name          NVARCHAR(100) NOT NULL,
    description   NVARCHAR(MAX),
    department_id INT           REFERENCES dbo.departments(id) ON DELETE SET NULL,
    status        NVARCHAR(20)  NOT NULL DEFAULT 'available'
                  CONSTRAINT chk_equipment_status CHECK (status IN ('available','in_use','maintenance','retired')),
    created_at    DATETIME      DEFAULT GETDATE()
);
GO

-- ================================================================
-- 4. COURSES
-- ================================================================
CREATE TABLE dbo.courses (
    id            INT           IDENTITY(1,1) PRIMARY KEY,
    title         NVARCHAR(100) NOT NULL,
    description   NVARCHAR(MAX),
    thumbnail_url NVARCHAR(255),
    category      NVARCHAR(50),
    difficulty    NVARCHAR(20)  DEFAULT 'beginner'
                  CONSTRAINT chk_courses_difficulty CHECK (difficulty IN ('beginner','intermediate','advanced')),
    duration_hrs  INT,
    instructor_id INT           REFERENCES dbo.users(id) ON DELETE SET NULL,
    is_published  BIT           NOT NULL DEFAULT 0,
    created_at    DATETIME      DEFAULT GETDATE()
);
CREATE INDEX idx_courses_instructor ON dbo.courses(instructor_id);
GO

-- ================================================================
-- 5. COHORTS
-- ================================================================
CREATE TABLE dbo.cohorts (
    id                  INT           IDENTITY(1,1) PRIMARY KEY,
    name                NVARCHAR(100) NOT NULL,
    description         NVARCHAR(MAX),
    department_id       INT           REFERENCES dbo.departments(id) ON DELETE SET NULL,
    instructor_id       INT           REFERENCES dbo.users(id)       ON DELETE SET NULL,
    start_date          DATE,
    end_date            DATE,
    max_students        INT           DEFAULT 30,
    is_active           BIT           NOT NULL DEFAULT 1,
    created_at          DATETIME      DEFAULT GETDATE(),
    member_student_ids  NVARCHAR(MAX),
    member_joined_at    DATETIME,
    course_ids          NVARCHAR(MAX),
    courses_assigned_at DATETIME
);
GO

-- ================================================================
-- 6. LESSONS
-- ================================================================
CREATE TABLE dbo.lessons (
    id           INT           IDENTITY(1,1) PRIMARY KEY,
    course_id    INT           NOT NULL REFERENCES dbo.courses(id) ON DELETE CASCADE,
    title        NVARCHAR(100) NOT NULL,
    content      NVARCHAR(MAX),
    video_url    NVARCHAR(255),
    [order]      INT           NOT NULL DEFAULT 0,
    duration_min INT,
    created_at   DATETIME      DEFAULT GETDATE()
);
CREATE INDEX idx_lessons_course ON dbo.lessons(course_id);
GO

-- ================================================================
-- 7. QUIZZES
-- ================================================================
CREATE TABLE dbo.quizzes (
    id          INT           IDENTITY(1,1) PRIMARY KEY,
    lesson_id   INT           NOT NULL REFERENCES dbo.lessons(id) ON DELETE CASCADE,
    title       NVARCHAR(100) NOT NULL,
    description NVARCHAR(MAX),
    pass_score  INT           NOT NULL DEFAULT 60,
    created_at  DATETIME      DEFAULT GETDATE()
);
GO

-- ================================================================
-- 8. QUIZ_QUESTIONS
-- ================================================================
CREATE TABLE dbo.quiz_questions (
    id       INT           IDENTITY(1,1) PRIMARY KEY,
    quiz_id  INT           NOT NULL REFERENCES dbo.quizzes(id) ON DELETE CASCADE,
    text     NVARCHAR(MAX) NOT NULL,
    option_a NVARCHAR(255) NOT NULL,
    option_b NVARCHAR(255) NOT NULL,
    option_c NVARCHAR(255),
    option_d NVARCHAR(255),
    answer   CHAR(1)       NOT NULL CONSTRAINT chk_qq_answer CHECK (answer IN ('a','b','c','d')),
    points   INT           NOT NULL DEFAULT 1
);
GO

-- ================================================================
-- 9. ENROLLMENTS
-- ================================================================
CREATE TABLE dbo.enrollments (
    id           INT      IDENTITY(1,1) PRIMARY KEY,
    student_id   INT      NOT NULL REFERENCES dbo.users(id)    ON DELETE CASCADE,
    course_id    INT      NOT NULL REFERENCES dbo.courses(id),
    progress     INT      NOT NULL DEFAULT 0 CONSTRAINT chk_enroll_progress CHECK (progress >= 0 AND progress <= 100),
    completed    BIT      NOT NULL DEFAULT 0,
    score        FLOAT,
    enrolled_at  DATETIME DEFAULT GETDATE(),
    completed_at DATETIME,
    CONSTRAINT uq_enrollment UNIQUE (student_id, course_id)
);
CREATE INDEX idx_enrollments_student ON dbo.enrollments(student_id);
CREATE INDEX idx_enrollments_course  ON dbo.enrollments(course_id);
GO

-- ================================================================
-- 10. SIMULATIONS
-- ================================================================
CREATE TABLE dbo.simulations (
    id            INT           IDENTITY(1,1) PRIMARY KEY,
    title         NVARCHAR(100) NOT NULL,
    description   NVARCHAR(MAX),
    scenario      NVARCHAR(MAX),
    difficulty    NVARCHAR(20)  DEFAULT 'intermediate'
                  CONSTRAINT chk_sim_difficulty CHECK (difficulty IN ('beginner','intermediate','advanced')),
    category      NVARCHAR(50),
    duration_min  INT           DEFAULT 30,
    course_id     INT           REFERENCES dbo.courses(id) ON DELETE SET NULL,
    equipment_ids NVARCHAR(MAX),
    is_active     BIT           NOT NULL DEFAULT 1,
    created_at    DATETIME      DEFAULT GETDATE()
);
GO

-- ================================================================
-- 11. SIMULATION_SESSIONS
-- ================================================================
CREATE TABLE dbo.simulation_sessions (
    id            INT          IDENTITY(1,1) PRIMARY KEY,
    simulation_id INT          NOT NULL REFERENCES dbo.simulations(id) ON DELETE CASCADE,
    student_id    INT          NOT NULL REFERENCES dbo.users(id),
    instructor_id INT          REFERENCES dbo.users(id),
    status        NVARCHAR(20) NOT NULL DEFAULT 'pending'
                  CONSTRAINT chk_session_status CHECK (status IN ('pending','in_progress','completed','failed')),
    started_at    DATETIME,
    ended_at      DATETIME,
    notes         NVARCHAR(MAX),
    created_at    DATETIME     DEFAULT GETDATE()
);
CREATE INDEX idx_sessions_student    ON dbo.simulation_sessions(student_id);
CREATE INDEX idx_sessions_simulation ON dbo.simulation_sessions(simulation_id);
GO

-- ================================================================
-- 12. SIMULATION_RESULTS
-- ================================================================
CREATE TABLE dbo.simulation_results (
    id              INT      IDENTITY(1,1) PRIMARY KEY,
    session_id      INT      NOT NULL REFERENCES dbo.simulation_sessions(id) ON DELETE CASCADE,
    score           FLOAT    NOT NULL DEFAULT 0,
    clinical_score  FLOAT    DEFAULT 0,
    communication   FLOAT    DEFAULT 0,
    teamwork        FLOAT    DEFAULT 0,
    decision_making FLOAT    DEFAULT 0,
    feedback        NVARCHAR(MAX),
    passed          BIT      NOT NULL DEFAULT 0,
    recorded_at     DATETIME DEFAULT GETDATE()
);
GO

-- ================================================================
-- 13. PERFORMANCE_REPORTS
-- ================================================================
CREATE TABLE dbo.performance_reports (
    id               INT      IDENTITY(1,1) PRIMARY KEY,
    student_id       INT      NOT NULL REFERENCES dbo.users(id) ON DELETE CASCADE,
    instructor_id    INT      REFERENCES dbo.users(id),
    cohort_id        INT      REFERENCES dbo.cohorts(id),
    report_date      DATE     NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    avg_score        FLOAT    DEFAULT 0,
    simulations_done INT      DEFAULT 0,
    courses_done     INT      DEFAULT 0,
    strengths        NVARCHAR(MAX),
    areas_to_improve NVARCHAR(MAX),
    notes            NVARCHAR(MAX),
    created_at       DATETIME DEFAULT GETDATE()
);
GO

-- ================================================================
-- 14. NOTIFICATIONS
-- ================================================================
CREATE TABLE dbo.notifications (
    id         INT           IDENTITY(1,1) PRIMARY KEY,
    user_id    INT           NOT NULL REFERENCES dbo.users(id) ON DELETE CASCADE,
    title      NVARCHAR(150) NOT NULL,
    message    NVARCHAR(MAX),
    type       NVARCHAR(30)  DEFAULT 'info'
               CONSTRAINT chk_notif_type CHECK (type IN ('info','success','warning','error','reminder')),
    is_read    BIT           NOT NULL DEFAULT 0,
    link       NVARCHAR(255),
    created_at DATETIME      DEFAULT GETDATE()
);
CREATE INDEX idx_notifications_user ON dbo.notifications(user_id);
GO

-- ================================================================
-- 15. SUBSCRIPTIONS
-- FIX: 'plan' is a reserved keyword -> changed to [plan]
-- ================================================================
CREATE TABLE dbo.subscriptions (
    id         INT          IDENTITY(1,1) PRIMARY KEY,
    user_id    INT          NOT NULL REFERENCES dbo.users(id) ON DELETE CASCADE,
    [plan]     NVARCHAR(30) NOT NULL DEFAULT 'basic'
               CONSTRAINT chk_sub_plan CHECK ([plan] IN ('basic','pro','enterprise')),
    status     NVARCHAR(20) NOT NULL DEFAULT 'active'
               CONSTRAINT chk_sub_status CHECK (status IN ('active','expired','cancelled','trial')),
    price      FLOAT        NOT NULL DEFAULT 0,
    currency   NVARCHAR(5)  DEFAULT 'USD',
    started_at DATE         NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    expires_at DATE,
    auto_renew BIT          NOT NULL DEFAULT 1,
    created_at DATETIME     DEFAULT GETDATE()
);
GO

-- ================================================================
-- 16. PAYMENTS
-- ================================================================
CREATE TABLE dbo.payments (
    id              INT          IDENTITY(1,1) PRIMARY KEY,
    user_id         INT          NOT NULL REFERENCES dbo.users(id) ON DELETE CASCADE,
    subscription_id INT          REFERENCES dbo.subscriptions(id),
    amount          FLOAT        NOT NULL,
    currency        NVARCHAR(5)  DEFAULT 'USD',
    method          NVARCHAR(30) DEFAULT 'card'
                    CONSTRAINT chk_pay_method CHECK (method IN ('card','bank_transfer','cash','online')),
    status          NVARCHAR(20) NOT NULL DEFAULT 'completed'
                    CONSTRAINT chk_pay_status CHECK (status IN ('pending','completed','failed','refunded')),
    reference       NVARCHAR(100),
    paid_at         DATETIME     DEFAULT GETDATE()
);
GO

-- ================================================================
-- 17. AUDIT_LOGS
-- ================================================================
CREATE TABLE dbo.audit_logs (
    id         INT           IDENTITY(1,1) PRIMARY KEY,
    user_id    INT           REFERENCES dbo.users(id),
    action     NVARCHAR(100) NOT NULL,
    target     NVARCHAR(100),
    ip_address NVARCHAR(45),
    user_agent NVARCHAR(MAX),
    status     NVARCHAR(20)  DEFAULT 'success'
               CONSTRAINT chk_audit_status CHECK (status IN ('success','failed','suspicious')),
    details    NVARCHAR(MAX),
    created_at DATETIME      DEFAULT GETDATE()
);
CREATE INDEX idx_audit_user    ON dbo.audit_logs(user_id);
CREATE INDEX idx_audit_action  ON dbo.audit_logs(action);
CREATE INDEX idx_audit_created ON dbo.audit_logs(created_at);
GO

-- ================================================================
-- 18. SYSTEM_PULSE
-- ================================================================
CREATE TABLE dbo.system_pulse (
    id          INT          IDENTITY(1,1) PRIMARY KEY,
    metric      NVARCHAR(50) NOT NULL,
    value       FLOAT        NOT NULL,
    unit        NVARCHAR(20),
    recorded_at DATETIME     DEFAULT GETDATE()
);
CREATE INDEX idx_pulse_metric ON dbo.system_pulse(metric);
CREATE INDEX idx_pulse_time   ON dbo.system_pulse(recorded_at);
GO

-- ================================================================
-- SEED DATA
-- ================================================================

SET IDENTITY_INSERT dbo.users ON;
INSERT INTO dbo.users (id, name, email, password_hash, phone, role) VALUES
(1, N'Admin User',      N'admin@careflow.com', N'hashed_pw', N'+20-100-0000', N'admin'),
(2, N'Dr. Sarah Ahmed', N'sarah@careflow.com', N'hashed_pw', N'+20-100-0001', N'instructor'),
(3, N'Dr. Omar Khaled', N'omar@careflow.com',  N'hashed_pw', N'+20-100-0002', N'doctor'),
(4, N'Alice Smith',     N'alice@careflow.com', N'hashed_pw', N'+20-100-0003', N'student'),
(5, N'Bob Johnson',     N'bob@careflow.com',   N'hashed_pw', N'+20-100-0004', N'student'),
(6, N'Carol White',     N'carol@careflow.com', N'hashed_pw', N'+20-100-0005', N'student'),
(7, N'David Brown',     N'david@careflow.com', N'hashed_pw', N'+20-100-0006', N'student'),
(8, N'Dr. Mona Hassan', N'mona@careflow.com',  N'hashed_pw', N'+20-100-0007', N'instructor');
SET IDENTITY_INSERT dbo.users OFF;
GO

SET IDENTITY_INSERT dbo.departments ON;
INSERT INTO dbo.departments (id, name, description, head_id) VALUES
(1, N'Emergency Medicine', N'Emergency and First Aid Department', 3),
(2, N'Surgery',            N'General Surgery Department',         3),
(3, N'Pediatrics',         N'Pediatrics Department',              8),
(4, N'ICU',                N'Intensive Care Unit',                3);
SET IDENTITY_INSERT dbo.departments OFF;
GO

SET IDENTITY_INSERT dbo.equipment ON;
INSERT INTO dbo.equipment (id, name, description, department_id, status) VALUES
(1, N'Defibrillator',      N'Electric Shock Device', 1, N'available'),
(2, N'Ventilator',         N'Artificial Breathing',  4, N'in_use'),
(3, N'Ultrasound Machine', N'Ultrasound Device',     2, N'available'),
(4, N'ECG Monitor',        N'Heart Rate Monitor',    1, N'available'),
(5, N'Laparoscope',        N'Surgical Scope',        2, N'maintenance');
SET IDENTITY_INSERT dbo.equipment OFF;
GO

SET IDENTITY_INSERT dbo.courses ON;
INSERT INTO dbo.courses (id, title, description, category, difficulty, duration_hrs, instructor_id, is_published) VALUES
(1, N'Basic Life Support (BLS)',       N'CPR Basics',               N'Emergency',  N'beginner',     8,  2, 1),
(2, N'Advanced Cardiac Life Support',  N'ACLS',                     N'Emergency',  N'advanced',     16, 2, 1),
(3, N'Surgical Scrubbing & Sterility', N'Operating Room Sterility', N'Surgery',    N'intermediate', 10, 8, 1),
(4, N'ICU Patient Monitoring',         N'ICU Patient Care',         N'ICU',        N'advanced',     20, 2, 1),
(5, N'Pediatric Emergency Care',       N'Pediatric Emergencies',    N'Pediatrics', N'intermediate', 12, 8, 0);
SET IDENTITY_INSERT dbo.courses OFF;
GO

SET IDENTITY_INSERT dbo.cohorts ON;
INSERT INTO dbo.cohorts (id, name, description, department_id, instructor_id, start_date, end_date, max_students,
                         member_student_ids, member_joined_at, course_ids, courses_assigned_at) VALUES
(1, N'Spring 2024 - Emergency', N'Spring Batch - Emergency', 1, 2, '2024-03-01', '2024-06-30', 20,
   N'4,5', GETDATE(), N'1,2', GETDATE()),
(2, N'Fall 2024 - Surgery',     N'Fall Batch - Surgery',     2, 8, '2024-09-01', '2024-12-31', 15,
   N'6',   GETDATE(), N'3',   GETDATE()),
(3, N'Winter 2025 - ICU',       N'Winter Batch - ICU',       4, 2, '2025-01-01', '2025-04-30', 10,
   N'7',   GETDATE(), N'4',   GETDATE());
SET IDENTITY_INSERT dbo.cohorts OFF;
GO
SET IDENTITY_INSERT dbo.lessons ON;

INSERT INTO dbo.lessons (id, course_id, title, content, [order], duration_min) VALUES
(1,  1, N'Introduction to BLS',         N'BLS Overview',            1, 30),
(2,  1, N'Chest Compressions',           N'Chest Compression',       2, 45),
(3,  1, N'Airway Management',            N'Airway & Breathing',      3, 40),
(4,  1, N'AED Usage',                    N'AED Device Usage',        4, 35),
(5,  2, N'ACLS Overview',               N'ACLS Introduction',       1, 40),
(6,  2, N'Arrhythmia Recognition',       N'Heart Rhythm',            2, 60),
(7,  2, N'ACLS Algorithms',              N'ACLS Algorithms',         3, 90),
(8,  3, N'Sterile Field Setup',          N'Sterile Area Setup',      1, 45),
(9,  3, N'Surgical Instrument Handling', N'Surgical Tools Handling', 2, 60),
(10, 4, N'Vital Signs Monitoring',       N'Vital Signs Monitoring',  1, 50),
(11, 4, N'Ventilator Settings',          N'Ventilator Settings',     2, 70);
SET IDENTITY_INSERT dbo.lessons OFF;
GO

SET IDENTITY_INSERT dbo.quizzes ON;
INSERT INTO dbo.quizzes (id, lesson_id, title, pass_score) VALUES
(1,  2,  N'Chest Compressions Quiz', 70),
(2,  4,  N'AED Usage Quiz',          75),
(3,  6,  N'Arrhythmia Quiz',         80),
(4,  10, N'Vital Signs Quiz',        70);
SET IDENTITY_INSERT dbo.quizzes OFF;
GO

INSERT INTO dbo.quiz_questions (quiz_id, text, option_a, option_b, option_c, option_d, answer, points) VALUES
(1, N'What is the correct depth of chest compressions for adults?',
    N'2 cm', N'5-6 cm', N'10 cm', N'1 cm', 'b', 2),
(1, N'What is the correct rate of chest compressions per minute?',
    N'60-80', N'100-120', N'150-180', N'50-60', 'b', 2),
(2, N'What is the first step when using an AED?',
    N'Turn on device', N'Place pads', N'Ensure area safety', N'Press shock button', 'a', 2),
(3, N'What rhythm is this: wide and irregular QRS?',
    N'Atrial Fibrillation', N'Ventricular Fibrillation', N'Normal Sinus', N'SVT', 'b', 3);
GO

INSERT INTO dbo.enrollments (student_id, course_id, progress, completed, score) VALUES
(4, 1, 80,  0, 75.5),
(4, 2, 30,  0, NULL),
(5, 1, 100, 1, 90.0),
(6, 3, 50,  0, 65.0),
(7, 4, 20,  0, NULL);
GO

SET IDENTITY_INSERT dbo.simulations ON;
INSERT INTO dbo.simulations (id, title, description, scenario, difficulty, category, duration_min, course_id) VALUES
(1, N'Cardiac Arrest Scenario',
    N'Sudden cardiac arrest simulation',
    N'55-year-old patient with severe chest pain and loss of consciousness.',
    N'advanced', N'Emergency', 20, 1),
(2, N'Respiratory Failure in ICU',
    N'Acute respiratory failure simulation',
    N'ICU patient SpO2 dropped to 82%.',
    N'advanced', N'ICU', 25, 4),
(3, N'Pediatric Seizure',
    N'Child seizure simulation',
    N'3-year-old child with continuous seizures.',
    N'intermediate', N'Pediatrics', 15, 5);
SET IDENTITY_INSERT dbo.simulations OFF;
GO

SET IDENTITY_INSERT dbo.simulation_sessions ON;
INSERT INTO dbo.simulation_sessions (id, simulation_id, student_id, instructor_id, status, started_at, ended_at) VALUES
(1, 1, 4, 2, N'completed',   '2024-04-01 09:00', '2024-04-01 09:20'),
(2, 1, 5, 2, N'completed',   '2024-04-01 10:00', '2024-04-01 10:20'),
(3, 2, 7, 2, N'in_progress', '2024-04-02 11:00', NULL);
SET IDENTITY_INSERT dbo.simulation_sessions OFF;
GO

INSERT INTO dbo.simulation_results (session_id, score, clinical_score, communication, teamwork, decision_making, feedback, passed) VALUES
(1, 82.0, 85.0, 80.0, 78.0, 85.0, N'Good performance. Needs improvement in airway management.', 1),
(2, 91.0, 90.0, 95.0, 88.0, 91.0, N'Excellent performance. Fast decision making.', 1);
GO

INSERT INTO dbo.performance_reports (student_id, instructor_id, cohort_id, report_date, avg_score, simulations_done, courses_done, strengths, areas_to_improve) VALUES
(4, 2, 1, '2024-04-30', 78.5, 1, 0, N'Excellent chest compressions', N'Airway management'),
(5, 2, 1, '2024-04-30', 91.0, 1, 1, N'Overall excellent performance', N'Documentation and recording');
GO

INSERT INTO dbo.notifications (user_id, title, message, type) VALUES
(4, N'Enrolled in new course',   N'You have been enrolled in ACLS course.',              N'info'),
(4, N'Upcoming simulation',      N'You have a simulation session tomorrow at 9 AM',      N'reminder'),
(5, N'Course completed!',        N'Congratulations! You completed BLS course.',          N'success'),
(2, N'Performance report ready', N'Spring 2024 group performance report is available',   N'info');
GO

SET IDENTITY_INSERT dbo.subscriptions ON;
INSERT INTO dbo.subscriptions (id, user_id, [plan], status, price, started_at, expires_at) VALUES
(1, 1, N'enterprise', N'active', 299.99, '2024-01-01', '2025-01-01'),
(2, 2, N'pro',        N'active', 99.99,  '2024-01-01', '2025-01-01'),
(3, 8, N'pro',        N'active', 99.99,  '2024-01-01', '2025-01-01');
SET IDENTITY_INSERT dbo.subscriptions OFF;
GO

INSERT INTO dbo.payments (user_id, subscription_id, amount, method, status, reference) VALUES
(1, 1, 299.99, N'card',          N'completed', N'PAY-2024-001'),
(2, 2, 99.99,  N'bank_transfer', N'completed', N'PAY-2024-002'),
(8, 3, 99.99,  N'card',          N'completed', N'PAY-2024-003');
GO

INSERT INTO dbo.audit_logs (user_id, action, target, ip_address, status) VALUES
(1, N'login',         N'user:1',   N'192.168.1.1',  N'success'),
(1, N'create_course', N'course:5', N'192.168.1.1',  N'success'),
(2, N'login',         N'user:2',   N'192.168.1.10', N'success'),
(4, N'login',         N'user:4',   N'192.168.1.20', N'success'),
(4, N'submit_quiz',   N'quiz:1',   N'192.168.1.20', N'success'),
(5, N'login',         N'user:5',   N'192.168.1.30', N'failed');
GO

INSERT INTO dbo.system_pulse (metric, value, unit) VALUES
(N'cpu',          45.2, N'%'),
(N'memory',       62.8, N'%'),
(N'active_users', 127,  N'count'),
(N'errors_24h',   3,    N'count'),
(N'uptime',       99.9, N'%');
GO
