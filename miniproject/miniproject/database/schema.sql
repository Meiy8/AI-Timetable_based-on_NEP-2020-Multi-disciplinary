-- AI-Based Timetable Generation System Aligned with NEP 2020 (SIH25091)
-- Full Normalized Relational Schema

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(200) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'student',
    department_id INT NULL,
    faculty_id INT NULL,
    class_id INT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS institutions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    academic_year VARCHAR(50) DEFAULT '2026-2027',
    semester_type VARCHAR(50) DEFAULT 'Odd',
    working_days INT DEFAULT 6,
    periods_per_day INT DEFAULT 8,
    slot_duration_minutes INT DEFAULT 50,
    start_time VARCHAR(20) DEFAULT '09:00',
    end_time VARCHAR(20) DEFAULT '17:00',
    lunch_period INT DEFAULT 4,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    description TEXT NULL,
    head_of_department VARCHAR(100) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS programs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department_id INT NOT NULL,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    degree_level VARCHAR(50) DEFAULT 'Undergraduate',
    duration_years INT DEFAULT 4,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS classes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department_id INT NOT NULL,
    program_id INT NULL,
    name VARCHAR(50) NOT NULL,
    year INT DEFAULT 3,
    semester INT DEFAULT 5,
    section VARCHAR(10) DEFAULT 'A',
    student_strength INT DEFAULT 60,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE,
    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS student_groups (
    id INT AUTO_INCREMENT PRIMARY KEY,
    class_id INT NOT NULL,
    name VARCHAR(50) NOT NULL,
    group_type VARCHAR(50) DEFAULT 'batch',
    student_count INT DEFAULT 30,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS faculty (
    id INT AUTO_INCREMENT PRIMARY KEY,
    faculty_id VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    department_id INT NOT NULL,
    designation VARCHAR(100) DEFAULT 'Assistant Professor',
    max_periods_per_day INT DEFAULT 4,
    max_periods_per_week INT DEFAULT 18,
    preferred_periods TEXT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS faculty_availability (
    id INT AUTO_INCREMENT PRIMARY KEY,
    faculty_id INT NOT NULL,
    day VARCHAR(20) NOT NULL,
    period INT NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    is_preferred BOOLEAN DEFAULT FALSE,
    reason VARCHAR(255) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    department_id INT NOT NULL,
    subject_type VARCHAR(50) DEFAULT 'Core',
    credits INT DEFAULT 3,
    hours_per_week INT DEFAULT 3,
    is_lab BOOLEAN DEFAULT FALSE,
    consecutive_periods INT DEFAULT 1,
    required_room_type VARCHAR(50) DEFAULT 'Classroom',
    requires_batch_split BOOLEAN DEFAULT FALSE,
    is_open_elective BOOLEAN DEFAULT FALSE,
    is_interdisciplinary BOOLEAN DEFAULT FALSE,
    is_multidisciplinary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS faculty_subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    faculty_id INT NOT NULL,
    subject_id INT NOT NULL,
    is_primary BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS rooms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    room_number VARCHAR(50) NOT NULL UNIQUE,
    building VARCHAR(100) DEFAULT 'Main Academic Block',
    floor INT DEFAULT 1,
    room_type VARCHAR(50) DEFAULT 'Classroom',
    capacity INT DEFAULT 60,
    equipment TEXT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS room_availability (
    id INT AUTO_INCREMENT PRIMARY KEY,
    room_id INT NOT NULL,
    day VARCHAR(20) NOT NULL,
    period INT NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    reason VARCHAR(255) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (room_id) REFERENCES rooms(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS course_offerings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    subject_id INT NOT NULL,
    class_id INT NULL,
    faculty_id INT NULL,
    room_id INT NULL,
    semester INT DEFAULT 5,
    academic_year VARCHAR(50) DEFAULT '2026-2027',
    is_shared BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
    FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE SET NULL,
    FOREIGN KEY (room_id) REFERENCES rooms(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS course_enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    offering_id INT NOT NULL,
    class_id INT NOT NULL,
    student_group_id INT NULL,
    enrolled_count INT DEFAULT 30,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (offering_id) REFERENCES course_offerings(id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
    FOREIGN KEY (student_group_id) REFERENCES student_groups(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS fixed_periods (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department_id INT NULL,
    class_id INT NULL,
    day VARCHAR(20) NOT NULL,
    period INT NOT NULL,
    activity_type VARCHAR(50) NOT NULL,
    subject_id INT NULL,
    faculty_id INT NULL,
    room_id INT NULL,
    student_group_id INT NULL,
    description TEXT NULL,
    is_locked BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE SET NULL,
    FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE SET NULL,
    FOREIGN KEY (room_id) REFERENCES rooms(id) ON DELETE SET NULL,
    FOREIGN KEY (student_group_id) REFERENCES student_groups(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS time_slots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    day VARCHAR(20) NOT NULL,
    day_index INT NOT NULL,
    period INT NOT NULL,
    start_time VARCHAR(20) NOT NULL,
    end_time VARCHAR(20) NOT NULL,
    is_break BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS timetable_versions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    version_number INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    hard_conflicts_count INT DEFAULT 0,
    soft_fitness_score FLOAT DEFAULT 100.0,
    total_slots_scheduled INT DEFAULT 0,
    fixed_periods_count INT DEFAULT 0,
    created_by VARCHAR(100) DEFAULT 'System',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS timetable_entries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    version_id INT NOT NULL,
    department_id INT NOT NULL,
    class_id INT NOT NULL,
    subject_id INT NOT NULL,
    faculty_id INT NULL,
    room_id INT NULL,
    student_group_id INT NULL,
    day VARCHAR(20) NOT NULL,
    period INT NOT NULL,
    is_locked BOOLEAN DEFAULT FALSE,
    is_ai_generated BOOLEAN DEFAULT TRUE,
    activity_type VARCHAR(50) DEFAULT 'Lecture',
    notes VARCHAR(255) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (version_id) REFERENCES timetable_versions(id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
    FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE SET NULL,
    FOREIGN KEY (room_id) REFERENCES rooms(id) ON DELETE SET NULL,
    FOREIGN KEY (student_group_id) REFERENCES student_groups(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS conflicts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    version_id INT NULL,
    conflict_type VARCHAR(100) NOT NULL,
    severity VARCHAR(20) DEFAULT 'HARD',
    day VARCHAR(20) NULL,
    period INT NULL,
    class_id INT NULL,
    faculty_id INT NULL,
    room_id INT NULL,
    subject_id INT NULL,
    description TEXT NOT NULL,
    resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (version_id) REFERENCES timetable_versions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS generation_runs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    version_id INT NULL,
    run_type VARCHAR(50) DEFAULT 'full',
    status VARCHAR(50) DEFAULT 'COMPLETED',
    solver_time_seconds FLOAT DEFAULT 0.0,
    hard_conflicts INT DEFAULT 0,
    soft_score FLOAT DEFAULT 0.0,
    fixed_periods_preserved_pct FLOAT DEFAULT 100.0,
    steps_log TEXT NULL,
    metrics_json TEXT NULL,
    error_message TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (version_id) REFERENCES timetable_versions(id) ON DELETE SET NULL
);
