import os

import psycopg2
from psycopg2.extras import RealDictCursor


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_db():

    database_url = os.getenv("DATABASE_URL")

    if not database_url:

        raise RuntimeError(
            "DATABASE_URL is not configured."
        )

    return psycopg2.connect(
        database_url,
        cursor_factory=RealDictCursor
    )


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def init_db():

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # APPLICATIONS TABLE
            # =================================================

            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS applications (

                    id SERIAL PRIMARY KEY,

                    application_number VARCHAR(30)
                        UNIQUE NOT NULL,

                    first_name VARCHAR(100)
                        NOT NULL,

                    middle_name VARCHAR(100),

                    last_name VARCHAR(100)
                        NOT NULL,

                    gender VARCHAR(30),

                    date_of_birth DATE,

                    phone VARCHAR(30)
                        NOT NULL,

                    email VARCHAR(150),

                    address TEXT,

                    state VARCHAR(100),

                    lga VARCHAR(100),

                    position_applied VARCHAR(150)
                        NOT NULL,

                    highest_qualification VARCHAR(150),

                    course_of_study VARCHAR(200),

                    institution VARCHAR(250),

                    graduation_year VARCHAR(10),

                    work_experience TEXT,

                    previous_employer VARCHAR(250),

                    previous_position VARCHAR(150),

                    reason_for_applying TEXT,

                    additional_information TEXT,

                    passport_filename VARCHAR(255),

                    passport_url TEXT,

                    cv_filename VARCHAR(255),

                    qualification_filename VARCHAR(255),

                    -- =========================================
                    -- APPLICATION STATUS
                    -- =========================================

                    status VARCHAR(50)
                        NOT NULL DEFAULT 'Pending',

                    admin_notes TEXT,

                    -- =========================================
                    -- APPLICANT PORTAL
                    -- =========================================

                    password_hash TEXT,

                    portal_active BOOLEAN
                        NOT NULL DEFAULT TRUE,

                    last_login TIMESTAMP,

                    -- =========================================
                    -- SHORTLISTING
                    -- =========================================

                    shortlisted_at TIMESTAMP,

                    -- =========================================
                    -- INTERVIEW
                    -- =========================================

                    interview_date TIMESTAMP,

                    interview_location TEXT,

                    interview_notes TEXT,

                    interview_status VARCHAR(50)
                        NOT NULL DEFAULT 'Not Scheduled',

                    -- =========================================
                    -- WHATSAPP NOTIFICATION
                    -- =========================================

                    notification_sent BOOLEAN
                        NOT NULL DEFAULT FALSE,

                    notification_sent_at TIMESTAMP,

                    -- =========================================
                    -- TIMESTAMPS
                    -- =========================================

                    submitted_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP,

                    updated_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP

                )
                """
            )
            cur.execute("""
                ALTER TABLE applications
                ADD COLUMN IF NOT EXISTS passport_url TEXT
            """)

            # =================================================
            # MIGRATION FOR EXISTING DATABASES
            # =================================================
            #
            # These ensure older PostgreSQL databases receive
            # columns that were added after the first deployment.
            #
            # =================================================


            # -------------------------------------------------
            # APPLICANT PORTAL
            # -------------------------------------------------

            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                password_hash TEXT
                """
            )


            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                portal_active BOOLEAN
                NOT NULL DEFAULT TRUE
                """
            )


            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                last_login TIMESTAMP
                """
            )


            # -------------------------------------------------
            # SHORTLISTING
            # -------------------------------------------------

            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                shortlisted_at TIMESTAMP
                """
            )


            # -------------------------------------------------
            # INTERVIEW
            # -------------------------------------------------

            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                interview_date TIMESTAMP
                """
            )


            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                interview_location TEXT
                """
            )


            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                interview_notes TEXT
                """
            )


            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                interview_status VARCHAR(50)
                NOT NULL DEFAULT 'Not Scheduled'
                """
            )


            # -------------------------------------------------
            # WHATSAPP NOTIFICATION
            # -------------------------------------------------

            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                notification_sent BOOLEAN
                NOT NULL DEFAULT FALSE
                """
            )


            cur.execute(
                """
                ALTER TABLE applications

                ADD COLUMN IF NOT EXISTS
                notification_sent_at TIMESTAMP
                """
            )


            # =================================================
            # ADMIN USERS
            # =================================================

            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS admin_users (

                    id SERIAL PRIMARY KEY,

                    username VARCHAR(100)
                        UNIQUE NOT NULL,

                    password_hash TEXT
                        NOT NULL,

                    full_name VARCHAR(150),

                    created_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP,

                    last_login TIMESTAMP

                )
                """
            )


            # =================================================
            # APPLICANT PORTAL MESSAGES
            # =================================================

            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS applicant_messages (

                    id SERIAL PRIMARY KEY,

                    application_id INTEGER
                        NOT NULL
                        REFERENCES applications(id)
                        ON DELETE CASCADE,

                    subject VARCHAR(200)
                        NOT NULL,

                    message TEXT
                        NOT NULL,

                    message_type VARCHAR(50)
                        NOT NULL DEFAULT 'General',

                    is_read BOOLEAN
                        NOT NULL DEFAULT FALSE,

                    created_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP

                )
                """
            )

        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS applicant_messages (
                    id SERIAL PRIMARY KEY,
                    application_id INTEGER NOT NULL,
                    subject VARCHAR(255),
                    message TEXT NOT NULL,
                    is_read BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cur.execute("""
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS
                message_type VARCHAR(50)
                DEFAULT 'General'
            """)

            # =================================================
            # INDEXES
            # =================================================

            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_applications_status

                ON applications(status)
                """
            )


            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_applications_submitted_at

                ON applications(submitted_at)
                """
            )


            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_applications_phone

                ON applications(phone)
                """
            )


            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_applications_application_number

                ON applications(application_number)
                """
            )


            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_applicant_messages_application

                ON applicant_messages(application_id)
                """
            )


            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_applicant_messages_read

                ON applicant_messages(is_read)
                """
            )
            cur.execute("""
                CREATE TABLE IF NOT EXISTS company_settings (
                    id SERIAL PRIMARY KEY,
                    company_name VARCHAR(255),
                    company_email VARCHAR(255),
                    company_phone VARCHAR(100),
                    company_address TEXT,
                    company_website VARCHAR(255),
                    footer_text TEXT,
                    logo VARCHAR(255)
                )
            """)

        with conn.cursor() as cur:

            cur.execute("""
                SELECT *
                FROM applications
                WHERE interview_date IS NOT NULL
                ORDER BY interview_date ASC
            """)

            interviews = cur.fetchall()

        with conn.cursor() as cur:

    # =========================================================
    # COMPANY SETTINGS COLUMNS
    # =========================================================

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_name VARCHAR(255)
            """)

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_email VARCHAR(255)
            """)

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_phone VARCHAR(100)
            """)

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_address TEXT
            """)

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_website VARCHAR(255)
            """)

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS footer_text TEXT
            """)

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS application_status VARCHAR(20)
                DEFAULT 'Open'
            """)

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS application_deadline DATE
            """)

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS logo VARCHAR(255)
            """)
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS available_positions (

                    id SERIAL PRIMARY KEY,

                    position_name VARCHAR(150)
                        UNIQUE NOT NULL,

                    description TEXT,

                    is_active BOOLEAN
                        DEFAULT TRUE,

                    created_at TIMESTAMP
                        DEFAULT CURRENT_TIMESTAMP

                )
                """
            )

            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS admin_username VARCHAR(100);
            
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS admin_password_hash TEXT;
                
                """
            )
            
            # =========================================================
            # ATTENDANCE SETTINGS COLUMNS
            # =========================================================
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS attendance_enabled
                BOOLEAN DEFAULT TRUE
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_latitude
                DOUBLE PRECISION
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_longitude
                DOUBLE PRECISION
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS attendance_radius
                INTEGER DEFAULT 200
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_in_start
                TIME DEFAULT '08:00:00'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_out_end
                TIME DEFAULT '17:00:00'
                """
            )
            
            
            # =========================================================
            # ATTENDANCE TABLE
            # =========================================================
            
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS attendance (
            
                    id SERIAL PRIMARY KEY,
            
                    worker_id INTEGER NOT NULL,
            
                    attendance_date DATE NOT NULL,
            
                    clock_in TIMESTAMP NULL,
            
                    clock_out TIMESTAMP NULL,
            
                    clock_in_latitude DOUBLE PRECISION NULL,
            
                    clock_in_longitude DOUBLE PRECISION NULL,
            
                    clock_out_latitude DOUBLE PRECISION NULL,
            
                    clock_out_longitude DOUBLE PRECISION NULL,
            
                    clock_in_location_verified BOOLEAN DEFAULT FALSE,
            
                    clock_out_location_verified BOOLEAN DEFAULT FALSE,
            
                    total_hours NUMERIC(10, 2) DEFAULT 0,
            
                    status VARCHAR(30) DEFAULT 'Present',
            
                    notes TEXT NULL,
            
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            
                    CONSTRAINT unique_worker_attendance
                        UNIQUE (worker_id, attendance_date)
                )
                """
            )
            

        # ============================================================
        # WORKER ID CARD FIELDS
        # ===========================================================        
            # Department assigned to the worker
            cur.execute("""
                ALTER TABLE applications
                ADD COLUMN IF NOT EXISTS department VARCHAR(150)
            """)
        
            # Permanent unique worker ID
            cur.execute("""
                ALTER TABLE applications
                ADD COLUMN IF NOT EXISTS worker_id VARCHAR(40)
            """)
        
            # Date the worker ID was issued
            cur.execute("""
                ALTER TABLE applications
                ADD COLUMN IF NOT EXISTS worker_id_issued_at TIMESTAMP
            """)
        
            # Assign IDs to workers who were already approved
            cur.execute("""
                UPDATE applications
                SET
                    worker_id = 'WK-' ||
                        TO_CHAR(CURRENT_DATE, 'YYYY') ||
                        '-' || LPAD(id::TEXT, 6, '0'),
        
                    worker_id_issued_at = COALESCE(
                        worker_id_issued_at,
                        CURRENT_TIMESTAMP
                    )
        
                WHERE
                    LOWER(COALESCE(status, '')) = 'approved'
                    AND worker_id IS NULL
            """)
        
            # Prevent duplicate worker IDs
            cur.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                idx_applications_worker_id_unique
                ON applications(worker_id)
                WHERE worker_id IS NOT NULL
            """)
        
       

            # =========================================================
            # ATTENDANCE INDEXES
            # =========================================================
            
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_attendance_worker
                ON attendance(worker_id)
                """
            )
            
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_attendance_date
                ON attendance(attendance_date)
                """
            )
            
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_attendance_worker_date
                ON attendance(worker_id, attendance_date)
                """
            )

            # =========================================================
            # ADVANCED ATTENDANCE SETTINGS
            # =========================================================
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS late_grace_minutes
                INTEGER DEFAULT 15
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS working_days
                VARCHAR(50) DEFAULT 'Monday,Tuesday,Wednesday,Thursday,Friday'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS require_location_for_clock_in
                BOOLEAN DEFAULT TRUE
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS require_location_for_clock_out
                BOOLEAN DEFAULT TRUE
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS allow_late_clock_in
                BOOLEAN DEFAULT TRUE
                """
            )

        # =========================================================
        # ATTENDANCE TIME SETTINGS
        # =========================================================
        
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_in_start
                TIME DEFAULT '06:00:00'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_in_end
                TIME DEFAULT '10:00:00'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_out_start
                TIME DEFAULT '15:00:00'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_out_end
                TIME DEFAULT '23:00:00'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS late_after_minutes
                INTEGER DEFAULT 15
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS early_before_minutes
                INTEGER DEFAULT 15
                """
            )
            # =========================================================
            # ATTENDANCE GPS SETTINGS
            # =========================================================
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS attendance_enabled
                BOOLEAN DEFAULT TRUE
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_latitude
                DOUBLE PRECISION
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_longitude
                DOUBLE PRECISION
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS attendance_radius
                INTEGER DEFAULT 200
                """
            )

            # =========================================================
            # ATTENDANCE SETTINGS COLUMNS
            # =========================================================
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS attendance_enabled
                BOOLEAN DEFAULT TRUE
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_latitude
                DOUBLE PRECISION
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS company_longitude
                DOUBLE PRECISION
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS attendance_radius
                INTEGER DEFAULT 200
                """
            )
            
            # =========================================================
            # ATTENDANCE TIME SETTINGS
            # =========================================================
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_in_start
                TIME DEFAULT '06:00:00'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_in_end
                TIME DEFAULT '10:00:00'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_out_start
                TIME DEFAULT '15:00:00'
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS clock_out_end
                TIME DEFAULT '23:00:00'
                """
            )
            
            # =========================================================
            # LATE / EARLY CLOCK-OUT SETTINGS
            # =========================================================
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS late_after_minutes
                INTEGER DEFAULT 15
                """
            )
            
            cur.execute(
                """
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS early_before_minutes
                INTEGER DEFAULT 15
                """
            )


            # ============================================================
            # INDIVIDUAL ATTENDANCE SETTINGS FOR APPROVED WORKERS
            # ============================================================

            cur.execute("""
                ALTER TABLE applications
                ADD COLUMN IF NOT EXISTS work_resumption_time TIME
            """)

            cur.execute("""
                ALTER TABLE applications
                ADD COLUMN IF NOT EXISTS work_grace_minutes INTEGER
                NOT NULL DEFAULT 15
            """)

            cur.execute("""
                ALTER TABLE applications
                ADD COLUMN IF NOT EXISTS late_deduction_amount NUMERIC(12, 2)
                NOT NULL DEFAULT 0
            """)

            cur.execute("""
                ALTER TABLE applications
                ADD COLUMN IF NOT EXISTS late_deduction_enabled BOOLEAN
                NOT NULL DEFAULT FALSE
            """)
            # ============================================================
            # PAYROLL TABLE
            # ============================================================
            
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS payroll (
            
                    id BIGSERIAL PRIMARY KEY,
            
                    application_id INTEGER NOT NULL,
            
                    payroll_month VARCHAR(30) NOT NULL,
            
                    basic_salary NUMERIC(14, 2)
                        NOT NULL DEFAULT 0,
            
                    allowance NUMERIC(14, 2)
                        NOT NULL DEFAULT 0,
            
                    bonus NUMERIC(14, 2)
                        NOT NULL DEFAULT 0,
            
                    deduction NUMERIC(14, 2)
                        NOT NULL DEFAULT 0,
            
                    net_salary NUMERIC(14, 2)
                        NOT NULL DEFAULT 0,
            
                    payment_status VARCHAR(30)
                        NOT NULL DEFAULT 'Pending',
            
                    paid_at TIMESTAMP,
            
                    created_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP,
            
                    updated_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP,
            
                    CONSTRAINT fk_payroll_application
            
                        FOREIGN KEY (application_id)
            
                        REFERENCES applications(id)
            
                        ON DELETE CASCADE,
            
                    CONSTRAINT unique_payroll_month
            
                        UNIQUE (
                            application_id,
                            payroll_month
                        )
                )
                """
            )


            # ============================================================
            # PAYROLL ATTENDANCE DATE RANGE
            # ============================================================

            cur.execute("""
                ALTER TABLE payroll
                ADD COLUMN IF NOT EXISTS attendance_period_start DATE
            """)

            cur.execute("""
                ALTER TABLE payroll
                ADD COLUMN IF NOT EXISTS attendance_period_end DATE
            """)

            # ============================================================
            # LATE ARRIVAL DEDUCTION HISTORY
            # One deduction per approved worker per attendance date
            # ============================================================

            cur.execute("""
                CREATE TABLE IF NOT EXISTS late_deductions (

                    id SERIAL PRIMARY KEY,

                    application_id INTEGER NOT NULL
                        REFERENCES applications(id)
                        ON DELETE CASCADE,

                    attendance_date DATE NOT NULL,

                    scheduled_time TIME NOT NULL,

                    grace_minutes INTEGER NOT NULL DEFAULT 15,

                    allowed_arrival_time TIME NOT NULL,

                    actual_clock_in TIMESTAMP NOT NULL,

                    minutes_late INTEGER NOT NULL DEFAULT 0,

                    deduction_amount NUMERIC(12, 2)
                        NOT NULL DEFAULT 0,

                    payroll_id INTEGER NULL
                        REFERENCES payroll(id)
                        ON DELETE SET NULL,

                    created_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP,

                    CONSTRAINT unique_worker_late_deduction
                        UNIQUE (application_id, attendance_date)
                )
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_late_deductions_application_date
                ON late_deductions(application_id, attendance_date)
            """)

            # =====================================================
            # APPLICANT MESSAGES / INTERVIEW COMMUNICATION
            # =====================================================

            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS applicant_messages (
                    id BIGSERIAL PRIMARY KEY,

                    application_id BIGINT NOT NULL,

                    message_type VARCHAR(30)
                        NOT NULL DEFAULT 'message',

                    subject VARCHAR(255),

                    message TEXT,

                    interview_date DATE,

                    interview_time TIME,

                    interview_location VARCHAR(500),

                    is_read BOOLEAN
                        NOT NULL DEFAULT FALSE,

                    created_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP,

                    CONSTRAINT fk_applicant_messages_application
                        FOREIGN KEY (application_id)
                        REFERENCES applications(id)
                        ON DELETE CASCADE
                )
                """
            )


            # =====================================================
            # INDEX - APPLICATION
            # =====================================================

            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_applicant_messages_application

                ON applicant_messages(application_id)
                """
            )


            # =====================================================
            # INDEX - UNREAD MESSAGES
            # =====================================================

            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_applicant_messages_unread

                ON applicant_messages(
                    application_id,
                    is_read
                )
                """
            )




            # =========================================================
            # AUTHORISED SIGNATURE COLUMN
            # =========================================================

            cur.execute("""
                ALTER TABLE company_settings
                ADD COLUMN IF NOT EXISTS signature_url TEXT
            """)


            # =====================================================
            # DAMAGE PAYMENT PORTAL TABLES
            # =====================================================

            # ============================================================
            # DAMAGE PAYMENT PORTAL TABLES
            # ============================================================

            cur.execute("""
                CREATE TABLE IF NOT EXISTS damage_payment_settings (
                    id SERIAL PRIMARY KEY,
                    payments_enabled BOOLEAN NOT NULL DEFAULT TRUE,
                    paystack_enabled BOOLEAN NOT NULL DEFAULT TRUE,
                    bank_transfer_enabled BOOLEAN NOT NULL DEFAULT FALSE,
                    preferred_method VARCHAR(30) NOT NULL DEFAULT 'paystack',
                    bank_name VARCHAR(150),
                    account_name VARCHAR(150),
                    account_number VARCHAR(30),
                    transfer_instructions TEXT,
                    currency VARCHAR(10) NOT NULL DEFAULT 'NGN',
                    receipt_prefix VARCHAR(20) NOT NULL DEFAULT 'DAMAGE',
                    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cur.execute("""
                INSERT INTO damage_payment_settings (id)
                VALUES (1)
                ON CONFLICT (id) DO NOTHING
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS damage_categories (
                    id SERIAL PRIMARY KEY,
                    category_name VARCHAR(150) NOT NULL UNIQUE,
                    default_amount NUMERIC(12, 2) NOT NULL DEFAULT 0,
                    description TEXT,
                    is_active BOOLEAN NOT NULL DEFAULT TRUE,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS damage_reports (
                    id SERIAL PRIMARY KEY,
                    application_id INTEGER NOT NULL
                        REFERENCES applications(id) ON DELETE CASCADE,
                    damage_title VARCHAR(200) NOT NULL,
                    damage_description TEXT NOT NULL,
                    damage_date DATE,
                    category_id INTEGER
                        REFERENCES damage_categories(id) ON DELETE SET NULL,
                    amount NUMERIC(12, 2) NOT NULL DEFAULT 0,
                    admin_notes TEXT,
                    status VARCHAR(30) NOT NULL DEFAULT 'Pending',
                    payment_status VARCHAR(30) NOT NULL DEFAULT 'Unpaid',
                    reviewed_by VARCHAR(150),
                    reviewed_at TIMESTAMP,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS damage_payments (
                    id SERIAL PRIMARY KEY,
                    damage_report_id INTEGER NOT NULL
                        REFERENCES damage_reports(id) ON DELETE CASCADE,
                    application_id INTEGER NOT NULL
                        REFERENCES applications(id) ON DELETE CASCADE,
                    payment_method VARCHAR(30) NOT NULL,
                    amount NUMERIC(12, 2) NOT NULL,
                    payment_reference VARCHAR(150) UNIQUE NOT NULL,
                    provider_reference VARCHAR(150),
                    status VARCHAR(30) NOT NULL DEFAULT 'Pending',
                    proof_of_payment TEXT,
                    admin_note TEXT,
                    verified_by VARCHAR(150),
                    verified_at TIMESTAMP,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_damage_reports_applicant
                ON damage_reports(application_id)
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_damage_reports_status
                ON damage_reports(status, payment_status)
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_damage_payments_report
                ON damage_payments(damage_report_id)
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_damage_payments_status
                ON damage_payments(status)
            """)


            cur.execute("""
                ALTER TABLE payroll
                ADD COLUMN IF NOT EXISTS other_deduction
                NUMERIC(14,2) NOT NULL DEFAULT 0
            """)
            
            cur.execute("""
                ALTER TABLE payroll
                ADD COLUMN IF NOT EXISTS other_deduction_reason
                TEXT
            """)
            # ============================================================
            # PAYROLL INDEXES
            # ============================================================
            
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_payroll_application
            
                ON payroll(application_id)
                """
            )
            
            
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_payroll_status
            
                ON payroll(payment_status)
                """
            )
            
            
            cur.execute(
                """
                CREATE INDEX IF NOT EXISTS
                idx_payroll_month
            
                ON payroll(payroll_month)
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS applicant_messages (
            
                    id BIGSERIAL PRIMARY KEY,
            
                    application_id BIGINT NOT NULL,
            
                    message_type VARCHAR(30)
                        NOT NULL DEFAULT 'message',
            
                    subject VARCHAR(255),
            
                    message TEXT,
            
                    interview_date DATE,
            
                    interview_time TIME,
            
                    interview_location VARCHAR(500),
            
                    is_read BOOLEAN
                        NOT NULL DEFAULT FALSE,
            
                    created_at TIMESTAMP
                        NOT NULL DEFAULT CURRENT_TIMESTAMP,
            
                    CONSTRAINT fk_applicant_messages_application
                        FOREIGN KEY (application_id)
                        REFERENCES applications(id)
                        ON DELETE CASCADE
                )
                """
            )
    # =========================================================
    # SAVE CHANGES
    # =========================================================

        # =====================================================
        # COMMIT
        # =====================================================

        conn.commit()


    except Exception:

        conn.rollback()

        raise


    finally:

        conn.close()
