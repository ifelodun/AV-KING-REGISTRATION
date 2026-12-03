import os
import random
import os
import io
import pandas as pd
import uuid
from datetime import datetime
from flask import jsonify
from urllib.parse import quote
from io import BytesIO
import requests
from datetime import datetime
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from PIL import Image as PILImage
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.lib.utils import ImageReader
from xml.sax.saxutils import escape
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.units import mm
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

import io
import os

from datetime import datetime

from flask import (
    send_file,
    redirect,
    url_for
)

from openpyxl import Workbook
from openpyxl.styles import (
    Font,
    Alignment,
    Border,
    Side,
    PatternFill
)
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins

from openpyxl.drawing.image import Image as XLImage
from flask import send_from_directory
import os
from datetime import datetime

current_time = datetime.now()

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    send_from_directory
)
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from dotenv import load_dotenv

from werkzeug.utils import secure_filename

from database import get_db, init_db
from damage_portal import damage_bp, damage_worker_bp
from flask import Flask, request, session, redirect, url_for, jsonify, render_template, flash, send_file
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NIGERIA_TZ = ZoneInfo("Africa/Lagos")

# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

import os
import cloudinary
import cloudinary.uploader

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)
# ============================================================
# APPLICATION
# ============================================================

app = Flask(__name__)
app.register_blueprint(damage_bp)
app.register_blueprint(damage_worker_bp)
app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "development-secret-key"
)


# ============================================================
# UPLOAD CONFIGURATION
# ============================================================

UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "static",
    "uploads"
)


os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


ALLOWED_IMAGE_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "webp"
}


ALLOWED_DOCUMENT_EXTENSIONS = {
    "pdf",
    "doc",
    "docx"
}


# ============================================================
# COMPANY INFORMATION
# ============================================================

COMPANY_NAME = "AV KING VET DRUG VENTURE"

COMPANY_MOTTO = "Your Needs, Our Priority"

COMPANY_EMAIL = "avkingvetdrug@gmail.com"

COMPANY_PHONE = "09058842501"

COMPANY_ADDRESS = (
    "NO11, HALLELUJAH SHOPPING COMPLEX, "
    "OPPOSITE POULTRY ASSOCIATION, "
    "EGBEDA, IYANA-AJIA, IBADAN"
)


# ============================================================
# AVAILABLE POSITIONS
# ============================================================

POSITIONS = [

    "Sales Representative",

    "Veterinary Drug Sales Assistant",

    "Store Assistant",

    "Account / Cashier",

    "Administrative Assistant",

    "Field Sales Representative",

    "Other"

]


# ============================================================
# GLOBAL TEMPLATE VARIABLES
# ============================================================

@app.context_processor
def inject_company_details():

    return {

        "company_name": COMPANY_NAME,

        "company_motto": COMPANY_MOTTO,

        "company_email": COMPANY_EMAIL,

        "company_phone": COMPANY_PHONE,

        "company_address": COMPANY_ADDRESS,

        "positions": POSITIONS

    }


# ============================================================
# FILE VALIDATION
# ============================================================

def allowed_file(filename, allowed_extensions):

    if not filename:
        return False

    if "." not in filename:
        return False

    extension = (
        filename.rsplit(".", 1)[1]
        .lower()
    )

    return extension in allowed_extensions


# ============================================================
# APPLICATION NUMBER
# ============================================================

# =========================================================
# GENERATE RANDOM APPLICATION NUMBER
# =========================================================

def generate_application_number(conn):

    while True:

        random_number = random.randint(
            1000,
            9999
        )

        application_number = (
            f"AV-APP-{random_number}"
        )

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id
                FROM applications
                WHERE application_number = %s
                LIMIT 1
                """,
                (application_number,)
            )

            existing = cur.fetchone()

        if not existing:

            return application_number


# ============================================================
# HOME
# ============================================================
@app.route("/")
def home():
    conn = get_db()

    try:
        cursor = conn.cursor()

        # Get company settings
        cursor.execute("""
            SELECT
                company_name,
                company_email,
                company_phone,
                company_address,
                company_website,
                footer_text,
                logo
            FROM company_settings
            LIMIT 1
        """)

        settings = cursor.fetchone()

        if settings:
            company_name = settings["company_name"] or "AV KING"
            company_logo = settings["logo"]
            footer_text = settings["footer_text"] or ""
        else:
            company_name = "AV KING"
            company_logo = None
            footer_text = ""

        return render_template(
            "careers.html",
            company_name=company_name,
            company_logo=company_logo,
            footer_text=footer_text,
            current_year=datetime.now().year
        )

    except Exception as e:
        app.logger.exception(
            "Error loading public home page"
        )

        # Fallback so the public homepage does not crash
        return render_template(
            "careers.html",
            company_name="AV KING",
            company_logo=None,
            footer_text="",
            current_year=datetime.now().year
        )

    finally:
        conn.close()

@app.context_processor
def utility_processor():

    def endpoint_exists(endpoint):

        return endpoint in app.view_functions

    return {
        "endpoint_exists": endpoint_exists
    }
    
@app.route("/setup-admin")
def setup_admin():

    username = "admin"
    password = "AVking@2026"
    full_name = "AV KING Administrator"

    password_hash = generate_password_hash(password)

    conn = get_db()

    try:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id
                FROM admin_users
                WHERE username = %s
                LIMIT 1
                """,
                (username,)
            )

            existing = cur.fetchone()

            if existing:
                return "Admin account already exists."

            cur.execute(
                """
                INSERT INTO admin_users (
                    username,
                    password_hash,
                    full_name
                )
                VALUES (%s, %s, %s)
                """,
                (
                    username,
                    password_hash,
                    full_name
                )
            )

        conn.commit()

        return """
        <h2>Admin account created successfully.</h2>
        <p>Username: admin</p>
        <p>Password: AVKing@2026</p>
        <p>You can now go to /admin/login</p>
        """

    except Exception as e:

        conn.rollback()

        return f"Error: {e}", 500

    finally:
        conn.close()

@app.route("/admin/interviews")
def admin_interviews():

    if not admin_required():
        return redirect(url_for("admin_login"))

    conn = get_db()

    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT *
                FROM applications
                WHERE interview_date IS NOT NULL
                ORDER BY interview_date ASC
            """)

            interviews = cur.fetchall()

    finally:
        conn.close()

    return render_template(
        "admin_interviews.html",
        interviews=interviews
    )

# ============================================================
# APPLICATION FORM
# ============================================================
@app.route(
    "/apply",
    methods=["GET", "POST"]
)
def apply():

    # ========================================================
    # CHECK APPLICATION SETTINGS
    # ========================================================

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    application_status,
                    application_deadline
                FROM company_settings
                ORDER BY id ASC
                LIMIT 1
                """
            )

            settings = cur.fetchone()

    except Exception:

        app.logger.exception(
            "Error checking application settings"
        )

        settings = None

    finally:

        conn.close()


    # ========================================================
    # DEFAULT SETTINGS
    # ========================================================

    application_status = "Closed"
    application_deadline = None

    if settings:

        application_status = (
            settings["application_status"]
            or "Closed"
        ).strip().capitalize()

        application_deadline = (
            settings["application_deadline"]
        )


    # ========================================================
    # APPLICATIONS MANUALLY CLOSED
    # ========================================================

    if application_status == "Closed":

        return render_template(
            "applications_closed.html"
        ), 403


    # ========================================================
    # CHECK APPLICATION DEADLINE
    # ========================================================

    if application_deadline:

        try:

            if hasattr(
                application_deadline,
                "date"
            ):

                deadline_date = (
                    application_deadline.date()
                )

            elif isinstance(
                application_deadline,
                str
            ):

                deadline_date = datetime.strptime(
                    application_deadline,
                    "%Y-%m-%d"
                ).date()

            else:

                deadline_date = application_deadline


            if datetime.now().date() > deadline_date:

                return render_template(
                    "applications_closed.html"
                ), 403


        except Exception:

            app.logger.exception(
                "Error checking application deadline"
            )

            return render_template(
                "applications_closed.html"
            ), 403


    # ========================================================
    # DISPLAY APPLICATION FORM
    # ========================================================

    if request.method == "GET":

        conn = get_db()

        try:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT
                        id,
                        position_name
                    FROM available_positions
                    WHERE is_active = TRUE
                    ORDER BY position_name ASC
                    """
                )

                positions = cur.fetchall()

        except Exception:

            app.logger.exception(
                "Error loading available positions"
            )

            positions = []

        finally:

            conn.close()


        return render_template(
            "apply.html",
            positions=positions
        )


    # ========================================================
    # POST APPLICATION
    # ========================================================

    first_name = request.form.get(
        "first_name",
        ""
    ).strip()

    middle_name = request.form.get(
        "middle_name",
        ""
    ).strip()

    last_name = request.form.get(
        "last_name",
        ""
    ).strip()

    gender = request.form.get(
        "gender",
        ""
    ).strip()

    date_of_birth = request.form.get(
        "date_of_birth",
        ""
    ).strip()


    # ========================================================
    # CONTACT INFORMATION
    # ========================================================

    phone = request.form.get(
        "phone",
        ""
    ).strip()

    email = request.form.get(
        "email",
        ""
    ).strip().lower()

    address = request.form.get(
        "address",
        ""
    ).strip()

    state = request.form.get(
        "state",
        ""
    ).strip()

    lga = request.form.get(
        "lga",
        ""
    ).strip()


    # ========================================================
    # APPLICATION INFORMATION
    # ========================================================

    position_applied = request.form.get(
        "position_applied",
        ""
    ).strip()


    # ========================================================
    # EDUCATION
    # ========================================================

    highest_qualification = request.form.get(
        "highest_qualification",
        ""
    ).strip()

    course_of_study = request.form.get(
        "course_of_study",
        ""
    ).strip()

    institution = request.form.get(
        "institution",
        ""
    ).strip()

    graduation_year = request.form.get(
        "graduation_year",
        ""
    ).strip()


    # ========================================================
    # WORK EXPERIENCE
    # ========================================================

    work_experience = request.form.get(
        "work_experience",
        ""
    ).strip()

    previous_employer = request.form.get(
        "previous_employer",
        ""
    ).strip()

    previous_position = request.form.get(
        "previous_position",
        ""
    ).strip()


    # ========================================================
    # ADDITIONAL INFORMATION
    # ========================================================

    reason_for_applying = request.form.get(
        "reason_for_applying",
        ""
    ).strip()

    additional_information = request.form.get(
        "additional_information",
        ""
    ).strip()


    # ========================================================
    # APPLICANT PORTAL PASSWORD
    # ========================================================

    portal_password = request.form.get(
        "portal_password",
        ""
    ).strip()

    confirm_portal_password = request.form.get(
        "confirm_portal_password",
        ""
    ).strip()


    # ========================================================
    # DECLARATION
    # ========================================================

    declaration = request.form.get(
        "declaration"
    )


    # ========================================================
    # FILES
    # ========================================================

    passport = request.files.get(
        "passport"
    )

    cv = request.files.get(
        "cv"
    )

    qualification = request.files.get(
        "qualification"
    )


    # ========================================================
    # BASIC VALIDATION
    # ========================================================

    if not first_name:

        flash(
            "Please enter your first name.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    if not last_name:

        flash(
            "Please enter your last name.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    if not phone:

        flash(
            "Please enter your phone number.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    if not position_applied:

        flash(
            "Please select the position you are applying for.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    # ========================================================
    # PASSWORD VALIDATION
    # ========================================================

    if not portal_password:

        flash(
            "Please create a password for your applicant portal.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    if len(portal_password) < 6:

        flash(
            "Your portal password must contain at least 6 characters.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    if portal_password != confirm_portal_password:

        flash(
            "The portal passwords do not match.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    # ========================================================
    # DECLARATION VALIDATION
    # ========================================================

    if not declaration:

        flash(
            "You must accept the declaration before submitting.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    # ========================================================
    # PASSPORT VALIDATION
    # ========================================================

    if not passport or not passport.filename:

        flash(
            "Please upload your passport photograph.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    if not allowed_file(
        passport.filename,
        ALLOWED_IMAGE_EXTENSIONS
    ):

        flash(
            "Passport must be JPG, JPEG, PNG or WEBP.",
            "error"
        )

        return render_template(
            "apply.html"
        )


    # ========================================================
    # CV VALIDATION
    # ========================================================

    if cv and cv.filename:

        if not allowed_file(
            cv.filename,
            ALLOWED_DOCUMENT_EXTENSIONS
        ):

            flash(
                "CV must be PDF, DOC or DOCX.",
                "error"
            )

            return render_template(
                "apply.html"
            )


    # ========================================================
    # QUALIFICATION VALIDATION
    # ========================================================

    if qualification and qualification.filename:

        if not allowed_file(
            qualification.filename,
            ALLOWED_DOCUMENT_EXTENSIONS
        ):

            flash(
                "Qualification document must be PDF, DOC or DOCX.",
                "error"
            )

            return render_template(
                "apply.html"
            )


    # ========================================================
    # DATABASE CONNECTION
    # ========================================================

    conn = get_db()

    uploaded_cloudinary_public_ids = []

    try:

        with conn.cursor() as cur:

            # ==================================================
            # FINAL APPLICATION STATUS CHECK
            # ==================================================

            cur.execute(
                """
                SELECT
                    application_status,
                    application_deadline
                FROM company_settings
                ORDER BY id ASC
                LIMIT 1
                """
            )

            current_settings = cur.fetchone()


            if not current_settings:

                conn.rollback()

                return render_template(
                    "applications_closed.html"
                ), 403


            # ==================================================
            # FINAL STATUS CHECK
            # ==================================================

            current_status = (
                current_settings["application_status"]
                or "Closed"
            ).strip().capitalize()


            if current_status == "Closed":

                conn.rollback()

                return render_template(
                    "applications_closed.html"
                ), 403


            # ==================================================
            # FINAL DEADLINE CHECK
            # ==================================================

            current_deadline = (
                current_settings["application_deadline"]
            )


            if current_deadline:

                if hasattr(
                    current_deadline,
                    "date"
                ):

                    current_deadline_date = (
                        current_deadline.date()
                    )

                elif isinstance(
                    current_deadline,
                    str
                ):

                    current_deadline_date = (
                        datetime.strptime(
                            current_deadline,
                            "%Y-%m-%d"
                        ).date()
                    )

                else:

                    current_deadline_date = (
                        current_deadline
                    )


                if datetime.now().date() > current_deadline_date:

                    conn.rollback()

                    return render_template(
                        "applications_closed.html"
                    ), 403


            # ==================================================
            # GENERATE APPLICATION NUMBER
            # ==================================================

            application_number = (
                generate_application_number(conn)
            )


            app.logger.info(
                "Generated application number: %s",
                application_number
            )


            # ==================================================
            # HASH PASSWORD
            # ==================================================

            password_hash = generate_password_hash(
                portal_password
            )


            # ==================================================
            # INITIALIZE CLOUDINARY URL VARIABLES
            # ==================================================

            passport_filename = None
            cv_filename = None
            qualification_filename = None


            # ==================================================
            # VERIFY CLOUDINARY CONFIGURATION
            # ==================================================

            cloudinary_cloud_name = os.getenv(
                "CLOUDINARY_CLOUD_NAME"
            )

            cloudinary_api_key = os.getenv(
                "CLOUDINARY_API_KEY"
            )

            cloudinary_api_secret = os.getenv(
                "CLOUDINARY_API_SECRET"
            )


            if not cloudinary_cloud_name:

                raise RuntimeError(
                    "CLOUDINARY_CLOUD_NAME is not configured."
                )


            if not cloudinary_api_key:

                raise RuntimeError(
                    "CLOUDINARY_API_KEY is not configured."
                )


            if not cloudinary_api_secret:

                raise RuntimeError(
                    "CLOUDINARY_API_SECRET is not configured."
                )


            # ==================================================
            # UPLOAD PASSPORT TO CLOUDINARY
            # ==================================================

            if passport and passport.filename:

                try:

                    passport_result = (
                        cloudinary.uploader.upload(
                            passport,
                            folder="av_king/applicants/passports",
                            public_id=(
                                f"{application_number}_passport"
                            ),
                            resource_type="image",
                            overwrite=False
                        )
                    )


                    passport_filename = (
                        passport_result.get(
                            "secure_url"
                        )
                    )


                    passport_public_id = (
                        passport_result.get(
                            "public_id"
                        )
                    )


                    if passport_public_id:

                        uploaded_cloudinary_public_ids.append(
                            (
                                passport_public_id,
                                "image"
                            )
                        )


                    if not passport_filename:

                        raise RuntimeError(
                            "Cloudinary did not return a passport URL."
                        )


                    app.logger.info(
                        "PASSPORT UPLOADED TO CLOUDINARY: %s",
                        passport_filename
                    )


                except Exception:

                    app.logger.exception(
                        "Error uploading applicant passport to Cloudinary"
                    )

                    raise RuntimeError(
                        "Unable to upload passport photograph. Please try again."
                    )


            # ==================================================
            # UPLOAD CV TO CLOUDINARY
            # ==================================================

            if cv and cv.filename:

                try:

                    cv_result = (
                        cloudinary.uploader.upload(
                            cv,
                            folder="av_king/applicants/cvs",
                            public_id=(
                                f"{application_number}_cv"
                            ),
                            resource_type="raw",
                            overwrite=False
                        )
                    )


                    cv_filename = (
                        cv_result.get(
                            "secure_url"
                        )
                    )


                    cv_public_id = (
                        cv_result.get(
                            "public_id"
                        )
                    )


                    if cv_public_id:

                        uploaded_cloudinary_public_ids.append(
                            (
                                cv_public_id,
                                "raw"
                            )
                        )


                    if not cv_filename:

                        raise RuntimeError(
                            "Cloudinary did not return a CV URL."
                        )


                    app.logger.info(
                        "CV UPLOADED TO CLOUDINARY: %s",
                        cv_filename
                    )


                except Exception:

                    app.logger.exception(
                        "Error uploading applicant CV to Cloudinary"
                    )

                    raise RuntimeError(
                        "Unable to upload CV. Please try again."
                    )


            # ==================================================
            # UPLOAD QUALIFICATION TO CLOUDINARY
            # ==================================================

            if qualification and qualification.filename:

                try:

                    qualification_result = (
                        cloudinary.uploader.upload(
                            qualification,
                            folder="av_king/applicants/qualifications",
                            public_id=(
                                f"{application_number}_qualification"
                            ),
                            resource_type="raw",
                            overwrite=False
                        )
                    )


                    qualification_filename = (
                        qualification_result.get(
                            "secure_url"
                        )
                    )


                    qualification_public_id = (
                        qualification_result.get(
                            "public_id"
                        )
                    )


                    if qualification_public_id:

                        uploaded_cloudinary_public_ids.append(
                            (
                                qualification_public_id,
                                "raw"
                            )
                        )


                    if not qualification_filename:

                        raise RuntimeError(
                            "Cloudinary did not return a qualification URL."
                        )


                    app.logger.info(
                        "QUALIFICATION UPLOADED TO CLOUDINARY: %s",
                        qualification_filename
                    )


                except Exception:

                    app.logger.exception(
                        "Error uploading qualification to Cloudinary"
                    )

                    raise RuntimeError(
                        "Unable to upload qualification document. Please try again."
                    )


            # ==================================================
            # INSERT APPLICATION
            # ==================================================

            cur.execute(
                """
                INSERT INTO applications (

                    application_number,

                    first_name,
                    middle_name,
                    last_name,

                    gender,
                    date_of_birth,

                    phone,
                    email,

                    address,
                    state,
                    lga,

                    position_applied,

                    highest_qualification,
                    course_of_study,
                    institution,
                    graduation_year,

                    work_experience,
                    previous_employer,
                    previous_position,

                    reason_for_applying,
                    additional_information,

                    passport_filename,
                    cv_filename,
                    qualification_filename,

                    password_hash,

                    portal_active,

                    status

                )

                VALUES (

                    %s,

                    %s,
                    %s,
                    %s,

                    %s,
                    %s,

                    %s,
                    %s,

                    %s,
                    %s,
                    %s,

                    %s,

                    %s,
                    %s,
                    %s,
                    %s,

                    %s,
                    %s,
                    %s,

                    %s,
                    %s,

                    %s,
                    %s,
                    %s,

                    %s,

                    TRUE,

                    'Pending'

                )

                RETURNING id
                """,

                (
                    application_number,

                    first_name,
                    middle_name,
                    last_name,

                    gender,
                    date_of_birth or None,

                    phone,
                    email or None,

                    address,
                    state,
                    lga,

                    position_applied,

                    highest_qualification,
                    course_of_study,
                    institution,
                    graduation_year,

                    work_experience,
                    previous_employer,
                    previous_position,

                    reason_for_applying,
                    additional_information,

                    passport_filename,
                    cv_filename,
                    qualification_filename,

                    password_hash
                )
            )


            application = cur.fetchone()


        # ====================================================
        # COMMIT DATABASE TRANSACTION
        # ====================================================

        conn.commit()


        app.logger.info(
            "APPLICATION SUBMITTED SUCCESSFULLY: %s",
            application_number
        )


    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error submitting application"
        )


        # ====================================================
        # CLEAN UP CLOUDINARY FILES IF DATABASE INSERT FAILS
        # ====================================================

        for public_id, resource_type in (
            uploaded_cloudinary_public_ids
        ):

            try:

                cloudinary.uploader.destroy(
                    public_id,
                    resource_type=resource_type
                )

                app.logger.info(
                    "Removed Cloudinary upload after failed application: %s",
                    public_id
                )

            except Exception:

                app.logger.exception(
                    "Unable to clean up Cloudinary file: %s",
                    public_id
                )


        flash(
            "We could not submit your application at this time. Please try again.",
            "error"
        )


        return render_template(
            "apply.html"
        ), 500


    finally:

        conn.close()


    # ========================================================
    # SUCCESS
    # ========================================================

    return redirect(
        url_for(
            "application_success",
            application_number=application_number
        )
    )


@app.route(
    "/admin/application_status",
    methods=["POST"]
)
def admin_application_status():

    if session.get("role") != "admin":
        return redirect("/")

    status = request.form.get(
        "status",
        ""
    ).strip().lower()

    if status not in ["open", "closed"]:

        flash(
            "Invalid application status.",
            "error"
        )

        return redirect(
            url_for("settings")
        )

    applications_open = (
        status == "open"
    )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE company_settings
                SET applications_open = %s
                """,
                (applications_open,)
            )

        conn.commit()

        if applications_open:

            flash(
                "Applications are now OPEN.",
                "success"
            )

        else:

            flash(
                "Applications are now CLOSED.",
                "success"
            )

    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error updating application status"
        )

        flash(
            "Unable to update application status.",
            "error"
        )

    finally:

        conn.close()

    return redirect(
        url_for("settings")
    )

# ============================================================
# CREATE INITIAL ADMIN
# ============================================================

def create_initial_admin():

    username = os.getenv(
        "ADMIN_USERNAME"
    )

    password = os.getenv(
        "ADMIN_PASSWORD"
    )

    if not username or not password:
        return

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id
                FROM admin_users
                WHERE username = %s
                """,
                (username,)
            )

            existing = cur.fetchone()

            if existing:
                return


            password_hash = generate_password_hash(
                password
            )


            cur.execute(
                """
                INSERT INTO admin_users (
                    username,
                    password_hash,
                    full_name
                )

                VALUES (
                    %s,
                    %s,
                    %s
                )
                """,
                (
                    username,
                    password_hash,
                    "System Administrator"
                )
            )

        conn.commit()

    finally:

        conn.close()

# =========================================================
# COMPANY SETTINGS HELPER
# =========================================================

def get_company_settings():
    """
    Get the current company settings.

    Returns:
        dict-like row or None
    """

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT *
                FROM company_settings
                ORDER BY id ASC
                LIMIT 1
                """
            )

            settings = cur.fetchone()

            return settings

    except Exception:

        app.logger.exception(
            "Unable to load company settings."
        )

        return None

    finally:

        conn.close()
# ============================================================
# ADMIN LOGIN
# ============================================================
# =========================================================
# ADMIN LOGIN
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    # =========================================================
    # ALREADY LOGGED IN
    # =========================================================

    if session.get("admin_id"):

        session["role"] = "admin"
        session["admin_logged_in"] = True

        return redirect(
            url_for("admin_dashboard")
        )


    # =========================================================
    # GET REQUEST
    # =========================================================

    if request.method == "GET":

        return render_template(
            "admin_login.html"
        )


    # =========================================================
    # LOGIN DETAILS
    # =========================================================

    username = (
        request.form.get(
            "username",
            ""
        )
        .strip()
    )

    password = request.form.get(
        "password",
        ""
    )


    # =========================================================
    # VALIDATE LOGIN FIELDS
    # =========================================================

    if not username or not password:

        flash(
            "Please enter your username and password.",
            "error"
        )

        return render_template(
            "admin_login.html"
        )


    # =========================================================
    # GET ADMIN ACCOUNT
    # =========================================================

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    username,
                    password_hash,
                    full_name
                FROM admin_users
                WHERE username = %s
                LIMIT 1
                """,
                (username,)
            )

            admin = cur.fetchone()


    except Exception:

        app.logger.exception(
            "Unable to load administrator account."
        )

        flash(
            "Unable to connect to the administrator account.",
            "error"
        )

        return render_template(
            "admin_login.html"
        )

    finally:

        conn.close()


    # =========================================================
    # ADMIN ACCOUNT DOES NOT EXIST
    # =========================================================

    if not admin:

        flash(
            "Invalid username or password.",
            "error"
        )

        return render_template(
            "admin_login.html"
        )


    # =========================================================
    # STORED ADMIN DETAILS
    # =========================================================

    stored_password_hash = (
        admin["password_hash"]
        or ""
    )

    admin_id = admin["id"]

    admin_username = (
        admin["username"]
        or ""
    ).strip()

    admin_name = (
        admin["full_name"]
        or admin_username
    ).strip()


    # =========================================================
    # PASSWORD CONFIGURATION CHECK
    # =========================================================

    if not stored_password_hash:

        flash(
            "Administrator password has not been configured.",
            "error"
        )

        return render_template(
            "admin_login.html"
        )


    # =========================================================
    # VERIFY PASSWORD
    # =========================================================

    try:

        password_valid = check_password_hash(
            stored_password_hash,
            password
        )

    except Exception:

        app.logger.exception(
            "Error verifying administrator password."
        )

        password_valid = False


    # =========================================================
    # INVALID PASSWORD
    # =========================================================

    if not password_valid:

        flash(
            "Invalid username or password.",
            "error"
        )

        return render_template(
            "admin_login.html"
        )


    # =========================================================
    # LOGIN SUCCESS
    # =========================================================

    session.clear()


    # =========================================================
    # ADMIN SESSION
    # =========================================================

    session["admin_id"] = admin_id

    session["admin_username"] = admin_username

    session["admin_name"] = admin_name

    session["admin_logged_in"] = True

    session["role"] = "admin"


    # =========================================================
    # REDIRECT TO ADMIN DASHBOARD
    # =========================================================

    return redirect(
        url_for("admin_dashboard")
    )
# ============================================================
# ADMIN LOGOUT
# ============================================================
@app.route("/admin/logout")
def admin_logout():

    session.clear()

    flash(
        "You have been signed out successfully.",
        "success"
    )

    return redirect(
        url_for("admin_login")
    )
# ============================================================
# ADMIN AUTHENTICATION
# ============================================================

def admin_required():

    return bool(
        session.get("admin_id")
    )

# ============================================================
# APPLICATIONS MANAGEMENT
# ============================================================
# ============================================================
# ADMIN APPLICATIONS
# ============================================================

@app.route("/admin/applications")
def admin_applications():

    # ============================================================
    # ADMIN LOGIN CHECK
    # ============================================================

    if not admin_required():
        return redirect(url_for("admin_login"))


    # ============================================================
    # FILTERS
    # ============================================================

    search = request.args.get(
        "search",
        ""
    ).strip()

    status = request.args.get(
        "status",
        ""
    ).strip()

    position = request.args.get(
        "position",
        ""
    ).strip()


    # ============================================================
    # DATABASE CONNECTION
    # ============================================================

    conn = get_db()

    applications = []
    summary = None

    try:

        with conn.cursor() as cur:

            # ====================================================
            # APPLICATION QUERY
            # ====================================================

            query = """
                SELECT
                    id,
                    application_number,

                    first_name,
                    middle_name,
                    last_name,

                    phone,
                    email,

                    position_applied,
                    highest_qualification,

                    status,

                    passport_filename,
                    cv_filename,
                    qualification_filename,

                    submitted_at

                FROM applications

                WHERE 1=1
            """

            params = []


            # ====================================================
            # SEARCH
            # ====================================================

            if search:

                query += """
                    AND (
                        application_number ILIKE %s
                        OR first_name ILIKE %s
                        OR middle_name ILIKE %s
                        OR last_name ILIKE %s
                        OR phone ILIKE %s
                        OR email ILIKE %s
                    )
                """

                search_value = f"%{search}%"

                params.extend([
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value
                ])


            # ====================================================
            # STATUS FILTER
            # ====================================================

            if status:

                query += """
                    AND status = %s
                """

                params.append(status)


            # ====================================================
            # POSITION FILTER
            # ============================================================

            if position:

                query += """
                    AND position_applied ILIKE %s
                """

                params.append(
                    f"%{position}%"
                )


            # ====================================================
            # ORDER BY
            # ====================================================

            query += """
                ORDER BY
                    submitted_at DESC NULLS LAST,
                    id DESC
            """


            # ====================================================
            # EXECUTE APPLICATION QUERY
            # ====================================================

            cur.execute(
                query,
                params
            )

            applications = cur.fetchall()


            # ====================================================
            # SUMMARY COUNTS
            # ====================================================

            cur.execute(
                """
                SELECT
                    COUNT(*) AS total,

                    COUNT(*) FILTER (
                        WHERE status = 'Pending'
                    ) AS pending,

                    COUNT(*) FILTER (
                        WHERE status = 'Under Review'
                    ) AS under_review,

                    COUNT(*) FILTER (
                        WHERE status = 'Shortlisted'
                    ) AS shortlisted,

                    COUNT(*) FILTER (
                        WHERE status = 'Approved'
                    ) AS approved,

                    COUNT(*) FILTER (
                        WHERE status = 'Rejected'
                    ) AS rejected

                FROM applications
                """
            )

            summary = cur.fetchone()


    except Exception:

        app.logger.exception(
            "Error loading admin applications"
        )

        flash(
            "Unable to load applications at this time.",
            "error"
        )

        applications = []

        summary = {
            "total": 0,
            "pending": 0,
            "under_review": 0,
            "shortlisted": 0,
            "approved": 0,
            "rejected": 0
        }


    finally:

        conn.close()


    # ============================================================
    # SUMMARY VALUES
    # ============================================================

    total = (
        summary["total"]
        if summary
        else 0
    )

    pending = (
        summary["pending"]
        if summary
        else 0
    )

    under_review = (
        summary["under_review"]
        if summary
        else 0
    )

    shortlisted = (
        summary["shortlisted"]
        if summary
        else 0
    )

    approved = (
        summary["approved"]
        if summary
        else 0
    )

    rejected = (
        summary["rejected"]
        if summary
        else 0
    )


    # ============================================================
    # RENDER ADMIN APPLICATIONS
    # ============================================================

    return render_template(
        "admin_applications.html",

        applications=applications,

        total=total,
        pending=pending,
        under_review=under_review,
        shortlisted=shortlisted,
        approved=approved,
        rejected=rejected,

        search=search,
        selected_status=status,
        selected_position=position
    )


# ============================================================
# COMPANY SETTINGS CONTEXT
# ============================================================

@app.context_processor
def inject_company_settings():

    conn = None
    cur = None

    try:

        conn = get_db()

        cur = conn.cursor()

        cur.execute(
            """
            SELECT
                company_name,
                company_email,
                company_phone,
                company_address,
                company_website,
                footer_text,
                logo
            FROM company_settings
            ORDER BY id DESC
            LIMIT 1
            """
        )

        settings = cur.fetchone()


        if settings:

            return {
                "settings": settings,

                "company_name": (
                    settings["company_name"]
                    or "AV KING VETERINARY BUSINESS SUITE"
                ),

                "company_email": (
                    settings["company_email"]
                    or ""
                ),

                "company_phone": (
                    settings["company_phone"]
                    or ""
                ),

                "company_address": (
                    settings["company_address"]
                    or ""
                ),

                "company_website": (
                    settings["company_website"]
                    or ""
                ),

                "company_logo": (
                    settings["logo"]
                    or None
                )
            }


    except Exception:

        app.logger.exception(
            "Company settings context error"
        )


    finally:

        if cur:

            try:
                cur.close()
            except Exception:
                pass

        if conn:

            try:
                conn.close()
            except Exception:
                pass


    return {
        "settings": None,

        "company_name":
            "AV KING VETERINARY BUSINESS SUITE",

        "company_email":
            "",

        "company_phone":
            "",

        "company_address":
            "",

        "company_website":
            "",

        "company_logo":
            None
    }


# ============================================================
# VIEW APPLICATION DETAILS
# ============================================================

@app.route("/admin/applications/<int:application_id>", methods=["GET", "POST"])
def admin_application_details(application_id):

    # ============================================================
    # ADMIN LOGIN CHECK
    # ============================================================

    if not admin_required():
        return redirect(url_for("admin_login"))

    # ============================================================
    # DATABASE CONNECTION
    # ============================================================

    conn = get_db()

    application = None

    try:
        with conn.cursor() as cur:

            # ====================================================
            # UPDATE APPLICANT DEPARTMENT
            # ====================================================

            if request.method == "POST":

                department_value = request.form.get(
                    "department", ""
                ).strip()

                cur.execute(
                    """
                    UPDATE applications
                    SET
                        department = CASE
                            WHEN NULLIF(BTRIM(%s), '') IS NOT NULL
                            THEN BTRIM(%s)
                            ELSE department
                        END,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                    """,
                    (
                        department_value,
                        department_value,
                        application_id
                    )
                )

                conn.commit()

                flash(
                    "Applicant department updated successfully.",
                    "success"
                )

            # ====================================================
            # LOAD APPLICATION DETAILS
            # ====================================================

            cur.execute(
                """
                SELECT *
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (application_id,)
            )

            application = cur.fetchone()

    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error loading/updating application details: %s",
            application_id
        )

        flash(
            "Unable to load or update application details.",
            "error"
        )

        return redirect(
            url_for("admin_applications")
        )

    finally:

        conn.close()

    # ============================================================
    # APPLICATION NOT FOUND
    # ============================================================

    if not application:

        flash(
            "Application not found.",
            "error"
        )

        return redirect(
            url_for("admin_applications")
        )

    # ============================================================
    # RENDER APPLICATION DETAILS
    # ============================================================

    return render_template(
        "admin_application_details.html",
        application=application
        )
    

# ============================================================
# ADMIN EDIT APPROVED APPLICANT APPLICATION NUMBER
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/application-number",
    methods=["POST"]
)
def update_approved_application_number(application_id):

    # Only authenticated administrators may change this value.
    if not admin_required():
        return redirect(url_for("admin_login"))

    new_number = (
        request.form.get("application_number", "")
        .strip()
        .upper()
    )

    # Validate the application number.
    if (
        not new_number
        or len(new_number) > 50
        or not all(char.isalnum() or char in "-_/" for char in new_number)
    ):
        flash(
            "Enter a valid application number (letters, numbers, hyphens, underscores or slashes only; maximum 50 characters).",
            "error"
        )
        return redirect(url_for(
            "admin_application_details",
            application_id=application_id
        ))

    conn = get_db()

    try:
        with conn.cursor() as cur:

            # Find and lock the applicant's record.
            cur.execute(
                """
                SELECT id, status, application_number
                FROM applications
                WHERE id = %s
                FOR UPDATE
                """,
                (application_id,)
            )

            application = cur.fetchone()

            if not application:
                flash("Application not found.", "error")
                return redirect(url_for("admin_applications"))

            # Only approved applicants can have their numbers changed.
            if (application["status"] or "").strip().lower() != "approved":
                flash(
                    "The application number can only be changed after the applicant has been approved.",
                    "error"
                )
                return redirect(url_for(
                    "admin_application_details",
                    application_id=application_id
                ))

            # Check whether another applicant already uses this number.
            cur.execute(
                """
                SELECT id
                FROM applications
                WHERE UPPER(application_number) = %s
                  AND id <> %s
                LIMIT 1
                """,
                (new_number, application_id)
            )

            duplicate = cur.fetchone()

            if duplicate:
                flash(
                    "That application number is already assigned to another applicant. Please choose a different number.",
                    "error"
                )
                return redirect(url_for(
                    "admin_application_details",
                    application_id=application_id
                ))

            # Update the application number.
            cur.execute(
                """
                UPDATE applications
                SET application_number = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                """,
                (new_number, application_id)
            )

        conn.commit()

        flash(
            "Application number updated successfully. The applicant must use the new number for future portal logins.",
            "success"
        )

    except Exception:
        conn.rollback()

        app.logger.exception(
            "Error updating application number for application %s",
            application_id
        )

        flash(
            "Unable to update the application number. Please try again.",
            "error"
        )

    finally:
        conn.close()

    return redirect(url_for(
        "admin_application_details",
        application_id=application_id
    ))
# ============================================================
# ADMIN SEND MESSAGE TO APPLICANT
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/message",
    methods=["POST"]
)
def send_applicant_message(application_id):

    # --------------------------------------------------------
    # CHECK ADMIN LOGIN
    # --------------------------------------------------------

    if not admin_required():
        return redirect(
            url_for("admin_login")
        )


    # --------------------------------------------------------
    # GET FORM DATA
    # --------------------------------------------------------

    subject = (
        request.form.get(
            "subject",
            ""
        )
        .strip()
    )

    message = (
        request.form.get(
            "message",
            ""
        )
        .strip()
    )

    message_type = (
        request.form.get(
            "message_type",
            "General"
        )
        .strip()
    )


    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    if not subject:

        flash(
            "Please enter a message subject.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )


    if not message:

        flash(
            "Please enter the message.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )


    # --------------------------------------------------------
    # SAVE MESSAGE
    # --------------------------------------------------------

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # Check applicant exists

            cur.execute(
                """
                SELECT id
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (application_id,)
            )

            application = cur.fetchone()

            if not application:

                flash(
                    "Application not found.",
                    "error"
                )

                return redirect(
                    url_for("admin_applications")
                )


            # Insert message

            cur.execute(
                """
                INSERT INTO applicant_messages (

                    application_id,
                    subject,
                    message,
                    message_type,
                    is_read,
                    created_at

                )

                VALUES (

                    %s,
                    %s,
                    %s,
                    %s,
                    FALSE,
                    CURRENT_TIMESTAMP

                )
                """,

                (
                    application_id,
                    subject,
                    message,
                    message_type
                )
            )


        conn.commit()


    except Exception:

        conn.rollback()

        raise


    finally:

        conn.close()


    # --------------------------------------------------------
    # SUCCESS
    # --------------------------------------------------------

    flash(
        "Message sent to applicant successfully.",
        "success"
    )

    return redirect(
        url_for(
            "admin_application_details",
            application_id=application_id
        )
    )
# ============================================================
# UPDATE ADMIN NOTES
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/notes",
    methods=["POST"]
)
def update_application_notes(application_id):

    if not admin_required():
        return redirect(url_for("admin_login"))

    notes = (
        request.form.get(
            "admin_notes",
            ""
        )
        .strip()
    )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE applications

                SET
                    admin_notes = %s,
                    updated_at = CURRENT_TIMESTAMP

                WHERE id = %s
                """,
                (
                    notes,
                    application_id
                )
            )

        conn.commit()

    except Exception:

        conn.rollback()

        raise

    finally:

        conn.close()

    flash(
        "Recruitment notes saved successfully.",
        "success"
    )

    return redirect(
        url_for(
            "admin_application_details",
            application_id=application_id
        )
    )

# ============================================================
# DOWNLOAD APPLICATION DOCUMENT
# ============================================================

# ============================================================
# SECURE APPLICATION DOCUMENT
# ============================================================

@app.route(
    "/admin/application-file/<path:filename>"
)
def admin_application_file(filename):

    if not admin_required():
        return redirect(url_for("admin_login"))

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=False
    )

def send_shortlisted_whatsapp(application):

    phone = (
        application["phone"]
        or ""
    ).strip()

    if not phone:
        raise ValueError(
            "Applicant has no phone number."
        )


    # --------------------------------------------------------
    # COMPANY WHATSAPP NUMBER
    # --------------------------------------------------------

    company_whatsapp = os.getenv(
        "COMPANY_WHATSAPP",
        "2349058842501"
    )


    # --------------------------------------------------------
    # MESSAGE
    # --------------------------------------------------------

    message = f"""
Dear {application["first_name"]},

Congratulations!

We are pleased to inform you that you have been shortlisted for the next stage of the recruitment process at AV KING VET DRUG VENTURE.

Application Number:
{application["application_number"]}

Position:
{application["position_applied"]}

Please monitor your applicant portal for further information regarding the interview.

For enquiries, please contact us on WhatsApp:
+{company_whatsapp}

Thank you.

AV KING VET DRUG VENTURE
Your Needs, Our Priority
""".strip()


    # --------------------------------------------------------
    # TEMPORARY DEVELOPMENT MODE
    # --------------------------------------------------------

    app.logger.info(
        "SHORTLISTED WHATSAPP MESSAGE:\n%s",
        message
    )

    return True

# ============================================================
# ADMIN - SCHEDULE / UPDATE INTERVIEW
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/interview",
    methods=["POST"]
)
def update_application_interview(application_id):

    # ========================================================
    # ADMIN SECURITY
    # ========================================================

    if not admin_required():
        return redirect(
            url_for("admin_login")
        )


    # ========================================================
    # GET FORM DATA
    # ========================================================

    interview_date = (
        request.form.get(
            "interview_date",
            ""
        ).strip()
    )

    interview_location = (
        request.form.get(
            "interview_location",
            ""
        ).strip()
    )

    interview_notes = (
        request.form.get(
            "interview_notes",
            ""
        ).strip()
    )

    interview_status = (
        request.form.get(
            "interview_status",
            "Scheduled"
        ).strip()
    )


    # ========================================================
    # VALIDATION
    # ========================================================

    allowed_interview_statuses = {
        "Scheduled",
        "Completed",
        "Rescheduled",
        "Cancelled"
    }

    if interview_status not in allowed_interview_statuses:

        flash(
            "Invalid interview status.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )


    # ========================================================
    # INTERVIEW DATE VALIDATION
    # ========================================================

    if interview_date:

        try:

            datetime.strptime(
                interview_date,
                "%Y-%m-%dT%H:%M"
            )

        except ValueError:

            flash(
                "Invalid interview date and time.",
                "error"
            )

            return redirect(
                url_for(
                    "admin_application_details",
                    application_id=application_id
                )
            )


    # ========================================================
    # DATABASE
    # ========================================================

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # ------------------------------------------------
            # CHECK APPLICATION
            # ------------------------------------------------

            cur.execute(
                """
                SELECT
                    id,
                    first_name,
                    last_name,
                    application_number,
                    status
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (application_id,)
            )

            application = cur.fetchone()


            if not application:

                flash(
                    "Application not found.",
                    "error"
                )

                return redirect(
                    url_for("admin_applications")
                )


            # ------------------------------------------------
            # SAVE INTERVIEW
            # ------------------------------------------------

            cur.execute(
                """
                UPDATE applications

                SET

                    interview_date = %s,

                    interview_location = %s,

                    interview_notes = %s,

                    interview_status = %s,

                    updated_at = CURRENT_TIMESTAMP

                WHERE id = %s
                """,
                (
                    interview_date or None,
                    interview_location or None,
                    interview_notes or None,
                    interview_status,
                    application_id
                )
            )


            # ------------------------------------------------
            # CREATE PORTAL MESSAGE
            # ------------------------------------------------

            if interview_date:

                cur.execute(
                    """
                    INSERT INTO applicant_messages (

                        application_id,

                        subject,

                        message,

                        message_type

                    )

                    VALUES (

                        %s,

                        %s,

                        %s,

                        %s

                    )
                    """,
                    (
                        application_id,

                        "Interview Scheduled",

                        (
                            "Your interview has been scheduled.\n\n"
                            f"Date & Time: {interview_date}\n"
                            f"Location: {interview_location or 'To be confirmed'}\n\n"
                            f"Instructions: "
                            f"{interview_notes or 'Please check your applicant portal for further updates.'}"
                        ),

                        "Interview"
                    )
                )


        conn.commit()


    except Exception:

        conn.rollback()

        raise


    finally:

        conn.close()


    # ========================================================
    # SUCCESS
    # ========================================================

    flash(
        "Interview details saved successfully.",
        "success"
    )


    return redirect(
        url_for(
            "admin_application_details",
            application_id=application_id
        )
    )
@app.route("/applicant/dashboard")
def applicant_dashboard():

    if not session.get("applicant_id"):
        return redirect(url_for("applicant_login"))

    applicant_id = session["applicant_id"]

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT *
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (applicant_id,)
            )

            application = cur.fetchone()

    finally:

        conn.close()


    if not application:

        session.clear()

        return redirect(
            url_for("applicant_login")
        )


    return render_template(
        "applicant_dashboard.html",
        application=application
    )

@app.route(
    "/admin/positions",
    methods=["GET", "POST"]
)
def admin_positions():

    if not admin_required():
        return redirect(
            url_for("admin_login")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # ==================================================
            # ADD POSITION
            # ==================================================

            if request.method == "POST":

                position_name = (
                    request.form.get(
                        "position_name",
                        ""
                    ).strip()
                )

                description = (
                    request.form.get(
                        "description",
                        ""
                    ).strip()
                )

                if not position_name:

                    flash(
                        "Please enter a position name.",
                        "error"
                    )

                else:

                    cur.execute(
                        """
                        INSERT INTO available_positions
                        (
                            position_name,
                            description,
                            is_active
                        )
                        VALUES
                        (
                            %s,
                            %s,
                            TRUE
                        )
                        ON CONFLICT (position_name)
                        DO UPDATE SET
                            description = EXCLUDED.description,
                            is_active = TRUE
                        """,
                        (
                            position_name,
                            description or None
                        )
                    )

                    conn.commit()

                    flash(
                        "Position added successfully.",
                        "success"
                    )

                    return redirect(
                        url_for(
                            "admin_positions"
                        )
                    )


            # ==================================================
            # GET POSITIONS
            # ==================================================

            cur.execute(
                """
                SELECT
                    id,
                    position_name,
                    description,
                    is_active,
                    created_at
                FROM available_positions
                ORDER BY
                    is_active DESC,
                    position_name ASC
                """
            )

            positions = cur.fetchall()


    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error managing available positions"
        )

        flash(
            "Unable to manage positions.",
            "error"
        )

        positions = []


    finally:

        conn.close()


    return render_template(
        "admin_positions.html",
        positions=positions
    )


@app.route(
    "/admin/positions/<int:position_id>/edit",
    methods=["POST"]
)
def admin_edit_position(position_id):

    if not admin_required():
        return redirect(
            url_for("admin_login")
        )

    position_name = (
        request.form.get(
            "position_name",
            ""
        ).strip()
    )

    description = (
        request.form.get(
            "description",
            ""
        ).strip()
    )

    if not position_name:

        flash(
            "Position name is required.",
            "error"
        )

        return redirect(
            url_for("admin_positions")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE available_positions

                SET
                    position_name = %s,
                    description = %s

                WHERE id = %s
                """,
                (
                    position_name,
                    description or None,
                    position_id
                )
            )

        conn.commit()

        flash(
            "Position updated successfully.",
            "success"
        )

    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error editing position"
        )

        flash(
            "Unable to update position.",
            "error"
        )

    finally:

        conn.close()

    return redirect(
        url_for("admin_positions")
    )

@app.route(
    "/admin/positions/<int:position_id>/toggle",
    methods=["POST"]
)
def admin_toggle_position(position_id):

    if not admin_required():
        return redirect(
            url_for("admin_login")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE available_positions

                SET is_active =
                    NOT is_active

                WHERE id = %s
                """,
                (position_id,)
            )

        conn.commit()

        flash(
            "Position status updated.",
            "success"
        )

    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error changing position status"
        )

        flash(
            "Unable to change position status.",
            "error"
        )

    finally:

        conn.close()

    return redirect(
        url_for("admin_positions")
    )

# ============================================================
# SEND WHATSAPP NOTIFICATION
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/whatsapp"
)
def send_application_whatsapp(application_id):

    if not admin_required():
        return redirect(url_for("admin_login"))

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    first_name,
                    last_name,
                    phone,
                    application_number,
                    position_applied,
                    status
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (application_id,)
            )

            application = cur.fetchone()

    finally:

        conn.close()


    if not application:

        flash(
            "Application not found.",
            "error"
        )

        return redirect(
            url_for("admin_applications")
        )


    # ========================================================
    # ONLY SHORTLISTED APPLICANTS
    # ========================================================

    if application["status"] != "Shortlisted":

        flash(
            "WhatsApp notification is only available "
            "for shortlisted applicants.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )


    phone = (
        application["phone"] or ""
    ).strip()


    if not phone:

        flash(
            "This applicant does not have a valid phone number.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )


    # ========================================================
    # CONVERT NIGERIAN NUMBER TO INTERNATIONAL FORMAT
    # ========================================================

    whatsapp_phone = phone

    if whatsapp_phone.startswith("0"):

        whatsapp_phone = (
            "234"
            + whatsapp_phone[1:]
        )

    elif whatsapp_phone.startswith("+234"):

        whatsapp_phone = whatsapp_phone[1:]


    # ========================================================
    # MESSAGE
    # ========================================================

    applicant_name = (
        f"{application['first_name']} "
        f"{application['last_name']}"
    )


    message = (
        f"Dear {applicant_name},\n\n"

        f"Congratulations!\n\n"

        f"We are pleased to inform you that your "
        f"application for the position of "
        f"{application['position_applied']} at "
        f"{COMPANY_NAME} has been shortlisted "
        f"for the next stage of our recruitment process.\n\n"

        f"Application Number: "
        f"{application['application_number']}\n\n"

        f"Please log in to your Applicant Portal regularly "
        f"to check for further recruitment updates and "
        f"interview information.\n\n"

        f"Regards,\n"
        f"{COMPANY_NAME}\n"
        f"{COMPANY_PHONE}"
    )


    # ========================================================
    # WHATSAPP URL
    # ========================================================

    whatsapp_url = (
        "https://wa.me/"
        + whatsapp_phone
        + "?text="
        + quote(message)
    )


    return redirect(whatsapp_url)
# ============================================================
# UPDATE APPLICATION STATUS
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/status",
    methods=["POST"]
)
def update_application_status(application_id):

    if not admin_required():
        return redirect(url_for("admin_login"))

    new_status = (
        request.form.get("status", "")
        .strip()
    )

    department_value = (
        request.form.get("department", "")
        .strip()
    )


    allowed_statuses = {
        "Pending",
        "Under Review",
        "Shortlisted",
        "Approved",
        "Rejected"
    }

    if new_status not in allowed_statuses:

        flash(
            "Invalid application status.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # GET APPLICATION
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    first_name,
                    last_name,
                    phone,
                    application_number,
                    position_applied,
                    status,
                    notification_sent
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (application_id,)
            )

            application = cur.fetchone()


            if not application:

                flash(
                    "Application not found.",
                    "error"
                )

                return redirect(
                    url_for("admin_applications")
                )


            # =================================================
            # SHORTLISTED
            # =================================================

            if new_status == "Shortlisted":

                cur.execute(
                    """
                    UPDATE applications

                    SET
                        status = %s,

                        shortlisted_at =
                            COALESCE(
                                shortlisted_at,
                                CURRENT_TIMESTAMP
                            ),

                        updated_at =
                            CURRENT_TIMESTAMP

                    WHERE id = %s
                    """,
                    (
                        new_status,
                        application_id
                    )
                )


            # =================================================
            # OTHER STATUSES
            # =================================================


            else:
            
                cur.execute(
                    """
                    UPDATE applications
            
                    SET
                        status = %s,
            
                        department = COALESCE(
                            NULLIF(%s, ''),
                            department,
                            CASE
                                WHEN %s = 'Approved'
                                THEN position_applied
                                ELSE NULL
                            END
                        ),
            
                        worker_id = CASE
                            WHEN %s = 'Approved'
                            THEN COALESCE(
                                worker_id,
                                'WK-' ||
                                TO_CHAR(CURRENT_DATE, 'YYYY') ||
                                '-' || LPAD(id::TEXT, 6, '0')
                            )
                            ELSE worker_id
                        END,
            
                        worker_id_issued_at = CASE
                            WHEN %s = 'Approved'
                            THEN COALESCE(
                                worker_id_issued_at,
                                CURRENT_TIMESTAMP
                            )
                            ELSE worker_id_issued_at
                        END,
            
                        updated_at = CURRENT_TIMESTAMP
            
                    WHERE id = %s
                    """,
                    (
                        new_status,
                        department_value,
                        new_status,
                        new_status,
                        new_status,
                        application_id
                    )
                )


        conn.commit()


    except Exception:

        conn.rollback()

        raise

    finally:

        conn.close()


    # =========================================================
    # SHORTLISTED WHATSAPP NOTIFICATION
    # =========================================================

    if new_status == "Shortlisted":

        applicant_name = (
            f"{application['first_name']} "
            f"{application['last_name']}"
        )

        phone = (
            application["phone"]
            or ""
        ).strip()

        application_number = (
            application["application_number"]
        )

        position = (
            application["position_applied"]
        )


        # -----------------------------------------------------
        # NORMALIZE NIGERIAN PHONE NUMBER
        # -----------------------------------------------------

        whatsapp_phone = phone

        if whatsapp_phone.startswith("0"):

            whatsapp_phone = (
                "234"
                + whatsapp_phone[1:]
            )

        elif whatsapp_phone.startswith("+234"):

            whatsapp_phone = (
                whatsapp_phone[1:]
            )


        # -----------------------------------------------------
        # CREATE WHATSAPP MESSAGE
        # -----------------------------------------------------

        whatsapp_message = (
            f"Dear {applicant_name},\n\n"

            f"Congratulations!\n\n"

            f"We are pleased to inform you that your "
            f"application for the position of "
            f"{position} at {COMPANY_NAME} "
            f"has been shortlisted for the next stage "
            f"of our recruitment process.\n\n"

            f"Application Number: "
            f"{application_number}\n\n"

            f"Please log in to your Applicant Portal "
            f"regularly to check for further recruitment "
            f"updates and interview information.\n\n"

            f"Regards,\n"
            f"{COMPANY_NAME}\n"
            f"{COMPANY_PHONE}"
        )


        # -----------------------------------------------------
        # WHATSAPP LINK
        # -----------------------------------------------------

        from urllib.parse import quote

        whatsapp_url = (
            f"https://wa.me/"
            f"{whatsapp_phone}"
            f"?text="
            f"{quote(whatsapp_message)}"
        )


        # =====================================================
        # RECORD NOTIFICATION STATE
        # =====================================================

        conn = get_db()

        try:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    UPDATE applications

                    SET
                        notification_sent = TRUE,
                        notification_sent_at =
                            CURRENT_TIMESTAMP,

                        updated_at =
                            CURRENT_TIMESTAMP

                    WHERE id = %s
                    """,
                    (application_id,)
                )

            conn.commit()

        except Exception:

            conn.rollback()

            raise

        finally:

            conn.close()


        # =====================================================
        # SHOW ADMIN WHATSAPP ACTION
        # =====================================================

        flash(
            "Applicant shortlisted successfully. "
            "WhatsApp notification is ready to send.",
            "success"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id,
                whatsapp_url=whatsapp_url
            )
        )


    # =========================================================
    # OTHER STATUS
    # =========================================================

    flash(
        "Application status updated successfully.",
        "success"
    )

    return redirect(
        url_for(
            "admin_application_details",
            application_id=application_id
        )
    )

# =========================================================
# NIGERIA DATE / TIME HELPER
# =========================================================

from datetime import datetime
from zoneinfo import ZoneInfo


def get_nigeria_now():
    """
    Return the current date and time in Nigeria.

    Nigeria uses the Africa/Lagos timezone.
    """

    return datetime.now(
        ZoneInfo("Africa/Lagos")
    )
# ============================================================
# ADMIN DASHBOARD
# ============================================================

@app.route("/admin")
@app.route("/admin/dashboard")
def admin_dashboard():

    if not admin_required():

        return redirect(
            url_for("admin_login")
        )


    conn = get_db()

    try:

        with conn.cursor() as cur:

            # ----------------------------------------------
            # TOTAL APPLICATIONS
            # ----------------------------------------------

            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM applications
                """
            )

            total = cur.fetchone()["total"]


            # ----------------------------------------------
            # PENDING
            # ----------------------------------------------

            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Pending'
                """
            )

            pending = cur.fetchone()["total"]


            # ----------------------------------------------
            # UNDER REVIEW
            # ----------------------------------------------

            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Under Review'
                """
            )

            under_review = (
                cur.fetchone()["total"]
            )


            # ----------------------------------------------
            # SHORTLISTED
            # ----------------------------------------------

            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Shortlisted'
                """
            )

            shortlisted = (
                cur.fetchone()["total"]
            )


            # ----------------------------------------------
            # APPROVED
            # ----------------------------------------------

            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Approved'
                """
            )

            approved = (
                cur.fetchone()["total"]
            )


            # ----------------------------------------------
            # REJECTED
            # ----------------------------------------------

            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Rejected'
                """
            )

            rejected = (
                cur.fetchone()["total"]
            )


            # ----------------------------------------------
            # RECENT APPLICATIONS
            # ----------------------------------------------

            cur.execute(
                """
                SELECT

                    id,

                    application_number,

                    first_name,

                    middle_name,

                    last_name,

                    phone,

                    position_applied,

                    status,

                    submitted_at

                FROM applications

                ORDER BY submitted_at DESC

                LIMIT 10
                """
            )

            recent_applications = cur.fetchall()


    finally:

        conn.close()


    return render_template(
        "admin_dashboard.html",

        total=total,

        pending=pending,

        under_review=under_review,

        shortlisted=shortlisted,

        approved=approved,

        rejected=rejected,

        recent_applications=recent_applications
    )

# =========================================================
# ATTENDANCE STATUS HELPER
# =========================================================

def calculate_attendance_status(
    attendance,
    clock_in_start=None
):
    """
    Determine the official attendance status.

    Possible statuses:
        Present
        Late
        Incomplete
        Absent
    """

    # -----------------------------------------------------
    # NO ATTENDANCE RECORD
    # -----------------------------------------------------

    if not attendance:
        return "Absent"


    clock_in = attendance.get("clock_in")
    clock_out = attendance.get("clock_out")


    # -----------------------------------------------------
    # CLOCKED IN BUT NOT CLOCKED OUT
    # -----------------------------------------------------

    if clock_in and not clock_out:
        return "Incomplete"


    # -----------------------------------------------------
    # NO VALID CLOCK-IN
    # -----------------------------------------------------

    if not clock_in:
        return "Absent"


    # -----------------------------------------------------
    # CLOCKED IN + CLOCKED OUT
    # -----------------------------------------------------

    if clock_in and clock_out:

        # -----------------------------------------------
        # CHECK LATE
        # -----------------------------------------------

        if clock_in_start:

            try:

                if clock_in.time() > clock_in_start:
                    return "Late"

            except Exception:

                pass


        return "Present"


    # -----------------------------------------------------
    # FALLBACK
    # -----------------------------------------------------

    return (
        attendance.get("status")
        or "Absent"
    )

# =========================================================
# GET ATTENDANCE SETTINGS
# =========================================================

def get_attendance_settings(conn):

    with conn.cursor() as cur:

        cur.execute(
            """
            SELECT
                attendance_enabled,
                company_latitude,
                company_longitude,
                attendance_radius,
                clock_in_start,
                clock_out_end

            FROM company_settings

            ORDER BY id ASC

            LIMIT 1
            """
        )

        settings = cur.fetchone()


    # -----------------------------------------------------
    # DEFAULT SETTINGS
    # -----------------------------------------------------

    if not settings:

        return {
            "attendance_enabled": True,
            "company_latitude": None,
            "company_longitude": None,
            "attendance_radius": 200,
            "clock_in_start": None,
            "clock_out_end": None
        }


    return settings
# ============================================================
# ADMIN — ATTENDANCE MANAGEMENT
# ============================================================
@app.route("/admin/attendance")
def admin_attendance():

    # =========================================================
    # ADMIN ACCESS
    # =========================================================

    if not admin_required():
        return redirect(url_for("admin_login"))

    # =========================================================
    # SELECTED DATE
    # =========================================================

    selected_date = (
        request.args.get("date", "").strip()
        or datetime.now().strftime("%Y-%m-%d")
    )

    search = (
        request.args.get("search", "").strip()
    )

    conn = get_db()

    attendance_records = []

    total_staff = 0
    present_count = 0
    absent_count = 0
    incomplete_count = 0
    total_hours = 0

    try:

        with conn.cursor() as cur:

            # =================================================
            # GET APPROVED / ACTIVE WORKERS
            # =================================================

            worker_query = """
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    phone,
                    email,
                    position_applied,
                    status
                FROM applications
                WHERE
                    status = 'Approved'
                    AND portal_active = TRUE
            """

            worker_params = []

            # -------------------------------------------------
            # SEARCH
            # -------------------------------------------------

            if search:

                worker_query += """
                    AND (
                        application_number ILIKE %s
                        OR first_name ILIKE %s
                        OR middle_name ILIKE %s
                        OR last_name ILIKE %s
                        OR phone ILIKE %s
                        OR email ILIKE %s
                        OR position_applied ILIKE %s
                    )
                """

                search_value = f"%{search}%"

                worker_params.extend([
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value
                ])

            worker_query += """
                ORDER BY first_name ASC, last_name ASC
            """

            cur.execute(
                worker_query,
                worker_params
            )

            workers = cur.fetchall()

            total_staff = len(workers)

            # =================================================
            # GET ATTENDANCE FOR SELECTED DATE
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    worker_id,
                    attendance_date,
                    clock_in,
                    clock_out,

                    clock_in_latitude,
                    clock_in_longitude,

                    clock_out_latitude,
                    clock_out_longitude,

                    clock_in_location_verified,
                    clock_out_location_verified,

                    total_hours,
                    status,
                    notes

                FROM attendance

                WHERE attendance_date = %s
                """,
                (selected_date,)
            )

            attendance_rows = cur.fetchall()

            # =================================================
            # CONVERT TO DICTIONARY
            # =================================================

            attendance_map = {}

            for row in attendance_rows:

                attendance_map[
                    row["worker_id"]
                ] = row

            # =================================================
            # BUILD COMPLETE ATTENDANCE LIST
            # =================================================

            for worker in workers:

                attendance = attendance_map.get(
                    worker["id"]
                )

                # -------------------------------------------------
                # PRESENT
                # -------------------------------------------------

                if attendance:

                    clock_in = attendance["clock_in"]
                    clock_out = attendance["clock_out"]

                    if clock_in and clock_out:

                        record_status = "Present"

                        present_count += 1

                    elif clock_in:

                        record_status = "Incomplete"

                        incomplete_count += 1

                    else:

                        record_status = "Absent"

                        absent_count += 1

                    hours = (
                        float(
                            attendance["total_hours"] or 0
                        )
                    )

                    total_hours += hours

                    attendance_records.append({

                        "worker_id": worker["id"],

                        "application_number":
                            worker["application_number"],

                        "first_name":
                            worker["first_name"],

                        "middle_name":
                            worker["middle_name"],

                        "last_name":
                            worker["last_name"],

                        "phone":
                            worker["phone"],

                        "email":
                            worker["email"],

                        "position_applied":
                            worker["position_applied"],

                        "attendance_id":
                            attendance["id"],

                        "clock_in":
                            clock_in,

                        "clock_out":
                            clock_out,

                        "clock_in_latitude":
                            attendance[
                                "clock_in_latitude"
                            ],

                        "clock_in_longitude":
                            attendance[
                                "clock_in_longitude"
                            ],

                        "clock_out_latitude":
                            attendance[
                                "clock_out_latitude"
                            ],

                        "clock_out_longitude":
                            attendance[
                                "clock_out_longitude"
                            ],

                        "clock_in_location_verified":
                            attendance[
                                "clock_in_location_verified"
                            ],

                        "clock_out_location_verified":
                            attendance[
                                "clock_out_location_verified"
                            ],

                        "total_hours":
                            hours,

                        "status":
                            record_status,

                        "notes":
                            attendance["notes"]

                    })

                # -------------------------------------------------
                # NO ATTENDANCE RECORD = ABSENT
                # -------------------------------------------------

                else:

                    absent_count += 1

                    attendance_records.append({

                        "worker_id":
                            worker["id"],

                        "application_number":
                            worker["application_number"],

                        "first_name":
                            worker["first_name"],

                        "middle_name":
                            worker["middle_name"],

                        "last_name":
                            worker["last_name"],

                        "phone":
                            worker["phone"],

                        "email":
                            worker["email"],

                        "position_applied":
                            worker["position_applied"],

                        "attendance_id":
                            None,

                        "clock_in":
                            None,

                        "clock_out":
                            None,

                        "clock_in_latitude":
                            None,

                        "clock_in_longitude":
                            None,

                        "clock_out_latitude":
                            None,

                        "clock_out_longitude":
                            None,

                        "clock_in_location_verified":
                            False,

                        "clock_out_location_verified":
                            False,

                        "total_hours":
                            0,

                        "status":
                            "Absent",

                        "notes":
                            None

                    })

    except Exception:

        app.logger.exception(
            "Error loading admin attendance"
        )

        flash(
            "Unable to load attendance records.",
            "error"
        )

    finally:

        conn.close()

    # =========================================================
    # RENDER
    # =========================================================

    return render_template(

        "admin_attendance.html",

        attendance_records=attendance_records,

        selected_date=selected_date,

        search=search,

        total_staff=total_staff,

        present_count=present_count,

        absent_count=absent_count,

        incomplete_count=incomplete_count,

        total_hours=round(
            total_hours,
            2
        )

    )

# ============================================================
# INDIVIDUAL WORKER ATTENDANCE SETTINGS
# ============================================================

@app.route(
    "/admin/attendance/worker/<int:worker_id>/settings",
    methods=["GET", "POST"]
)
def admin_worker_attendance_settings(worker_id):

    if not admin_required():
        return redirect(url_for("admin_login"))

    conn = None

    try:
        conn = get_db()

        with conn.cursor() as cur:

            # Only approved and active workers are configurable.
            cur.execute("""
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    position_applied,
                    status,
                    portal_active,
                    work_resumption_time,
                    work_grace_minutes,
                    late_deduction_amount,
                    late_deduction_enabled
                FROM applications
                WHERE id = %s
                  AND LOWER(TRIM(COALESCE(status, ''))) = 'approved'
                  AND portal_active = TRUE
                LIMIT 1
            """, (worker_id,))

            worker = cur.fetchone()

            if not worker:
                flash(
                    "Only approved and active workers can have attendance settings.",
                    "error"
                )
                return redirect(url_for("admin_attendance"))

            if request.method == "POST":

                resumption_time = request.form.get(
                    "work_resumption_time", ""
                ).strip()

                grace_raw = request.form.get(
                    "work_grace_minutes", "15"
                ).strip()

                deduction_raw = request.form.get(
                    "late_deduction_amount", "0"
                ).strip()

                deduction_enabled = (
                    request.form.get("late_deduction_enabled") == "on"
                )

                if not resumption_time:
                    raise ValueError("Please enter the worker's resumption time.")

                try:
                    datetime.strptime(resumption_time, "%H:%M")
                except ValueError:
                    raise ValueError("Invalid resumption time.")

                try:
                    grace_minutes = int(grace_raw)
                except (TypeError, ValueError):
                    raise ValueError("Grace period must be a whole number.")

                try:
                    deduction_amount = float(deduction_raw)
                except (TypeError, ValueError):
                    raise ValueError("Enter a valid deduction amount.")

                if grace_minutes < 0 or grace_minutes > 240:
                    raise ValueError("Grace period must be between 0 and 240 minutes.")

                if deduction_amount < 0:
                    raise ValueError("Deduction amount cannot be negative.")

                if deduction_enabled and deduction_amount <= 0:
                    raise ValueError("Enter a deduction amount greater than zero.")

                cur.execute("""
                    UPDATE applications
                    SET
                        work_resumption_time = %s,
                        work_grace_minutes = %s,
                        late_deduction_amount = %s,
                        late_deduction_enabled = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                      AND LOWER(TRIM(COALESCE(status, ''))) = 'approved'
                      AND portal_active = TRUE
                """, (
                    resumption_time,
                    grace_minutes,
                    deduction_amount,
                    deduction_enabled,
                    worker_id
                ))

                if cur.rowcount != 1:
                    raise ValueError("Worker settings could not be saved.")

                conn.commit()

                flash(
                    "Worker attendance settings saved successfully.",
                    "success"
                )

                return redirect(
                    url_for(
                        "admin_worker_attendance_settings",
                        worker_id=worker_id
                    )
                )

        return render_template(
            "worker_attendance_settings.html",
            worker=worker
        )

    except ValueError as e:
        if conn:
            conn.rollback()

        flash(str(e), "error")

        return redirect(
            url_for(
                "admin_worker_attendance_settings",
                worker_id=worker_id
            )
        )

    except Exception:
        if conn:
            conn.rollback()

        app.logger.exception(
            "Unable to update individual worker attendance settings."
        )

        flash(
            "Unable to save attendance settings. Please try again.",
            "error"
        )

        return redirect(url_for("admin_attendance"))

    finally:
        if conn:
            conn.close()

@app.route("/admin/attendance/monthly")
def admin_monthly_attendance():

    # =========================================================
    # ADMIN ACCESS
    # =========================================================

    if not admin_required():
        return redirect(url_for("admin_login"))

    # =========================================================
    # SELECTED MONTH
    # =========================================================

    selected_month = (
        request.args.get("month", "").strip()
        or datetime.now().strftime("%Y-%m")
    )

    # Validate month
    try:

        month_start = datetime.strptime(
            selected_month,
            "%Y-%m"
        ).date()

    except ValueError:

        selected_month = datetime.now().strftime("%Y-%m")

        month_start = datetime.strptime(
            selected_month,
            "%Y-%m"
        ).date()

    # First day of next month
    if month_start.month == 12:

        next_month = month_start.replace(
            year=month_start.year + 1,
            month=1,
            day=1
        )

    else:

        next_month = month_start.replace(
            month=month_start.month + 1,
            day=1
        )

    month_end = next_month - timedelta(days=1)

    conn = get_db()

    attendance_records = []

    total_staff = 0
    total_present = 0
    total_absent = 0
    total_late = 0
    total_incomplete = 0
    total_hours = 0

    try:

        with conn.cursor() as cur:

            # =================================================
            # GET APPROVED / ACTIVE STAFF
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    phone,
                    email,
                    position_applied

                FROM applications

                WHERE
                    status = 'Approved'
                    AND portal_active = TRUE

                ORDER BY
                    first_name ASC,
                    last_name ASC
                """
            )

            workers = cur.fetchall()

            total_staff = len(workers)

            # =================================================
            # GET ATTENDANCE FOR THE MONTH
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    worker_id,
                    attendance_date,
                    clock_in,
                    clock_out,
                    total_hours,
                    status,
                    clock_in_location_verified,
                    clock_out_location_verified

                FROM attendance

                WHERE
                    attendance_date >= %s
                    AND attendance_date < %s

                ORDER BY
                    attendance_date ASC
                """,
                (
                    month_start,
                    next_month
                )
            )

            attendance_rows = cur.fetchall()

            # =================================================
            # ORGANIZE ATTENDANCE
            # =================================================

            attendance_map = {}

            for row in attendance_rows:

                worker_id = row["worker_id"]
                attendance_date = row["attendance_date"]

                attendance_map[
                    (
                        worker_id,
                        attendance_date
                    )
                ] = row

            # =================================================
            # WORKING DAYS
            # =================================================

            working_days = []

            current_date = month_start

            while current_date < next_month:

                # Monday = 0
                # Sunday = 6

                if current_date.weekday() < 5:

                    working_days.append(
                        current_date
                    )

                current_date += timedelta(days=1)

            total_working_days = len(
                working_days
            )

            # =================================================
            # BUILD EMPLOYEE MONTHLY REPORT
            # =================================================

            for worker in workers:

                worker_present = 0
                worker_absent = 0
                worker_late = 0
                worker_incomplete = 0
                worker_hours = 0

                daily_records = []

                for attendance_date in working_days:

                    attendance = attendance_map.get(
                        (
                            worker["id"],
                            attendance_date
                        )
                    )

                    # -----------------------------------------
                    # NO RECORD = ABSENT
                    # -----------------------------------------

                    if not attendance:

                        status = "Absent"

                        worker_absent += 1

                        total_absent += 1

                        daily_records.append({

                            "date": attendance_date,

                            "clock_in": None,

                            "clock_out": None,

                            "total_hours": 0,

                            "status": "Absent"

                        })

                        continue

                    # -----------------------------------------
                    # GET ATTENDANCE DATA
                    # -----------------------------------------

                    clock_in = attendance["clock_in"]
                    clock_out = attendance["clock_out"]

                    hours = float(
                        attendance["total_hours"] or 0
                    )

                    worker_hours += hours
                    total_hours += hours

                    # -----------------------------------------
                    # DETERMINE STATUS
                    # -----------------------------------------

                    # -----------------------------------------
                    # DETERMINE STATUS
                    # -----------------------------------------
                    
                    raw_status = str(
                        attendance["status"] or "Present"
                    ).strip().lower()
                    
                    if clock_in and raw_status == "late":
                    
                        # Preserve Late status even when clock-out
                        # has not yet been completed.
                        status = "Late"
                    
                        worker_late += 1
                        total_late += 1
                    
                        # Also record missing clock-out in the
                        # incomplete attendance summary.
                        if not clock_out:
                            worker_incomplete += 1
                            total_incomplete += 1
                    
                    elif clock_in and not clock_out:
                    
                        status = "Incomplete"
                    
                        worker_incomplete += 1
                        total_incomplete += 1
                    
                    elif clock_in and clock_out:
                    
                        status = "Present"
                    
                        worker_present += 1
                        total_present += 1
                    
                    else:
                    
                        status = "Absent"
                    
                        worker_absent += 1
                        total_absent += 1

                # =================================================
                # ATTENDANCE PERCENTAGE
                # =================================================

                if total_working_days > 0:

                    attendance_percentage = (
                        (
                            worker_present
                            + worker_late
                        )
                        / total_working_days
                    ) * 100

                else:

                    attendance_percentage = 0

                # =================================================
                # ADD EMPLOYEE REPORT
                # =================================================

                attendance_records.append({

                    "worker_id":
                        worker["id"],

                    "application_number":
                        worker["application_number"],

                    "first_name":
                        worker["first_name"],

                    "middle_name":
                        worker["middle_name"],

                    "last_name":
                        worker["last_name"],

                    "phone":
                        worker["phone"],

                    "email":
                        worker["email"],

                    "position_applied":
                        worker["position_applied"],

                    "present":
                        worker_present,

                    "absent":
                        worker_absent,

                    "late":
                        worker_late,

                    "incomplete":
                        worker_incomplete,

                    "total_hours":
                        round(
                            worker_hours,
                            2
                        ),

                    "attendance_percentage":
                        round(
                            attendance_percentage,
                            1
                        ),

                    "daily_records":
                        daily_records

                })

    except Exception:

        app.logger.exception(
            "Error loading monthly attendance"
        )

        flash(
            "Unable to load monthly attendance report.",
            "error"
        )

    finally:

        conn.close()

    # =========================================================
    # RENDER
    # =========================================================

    return render_template(
        "admin_monthly_attendance.html",

        attendance_records=attendance_records,

        selected_month=selected_month,

        month_start=month_start,

        month_end=month_end,

        total_working_days=total_working_days,

        total_staff=total_staff,

        total_present=total_present,

        total_absent=total_absent,

        total_late=total_late,

        total_incomplete=total_incomplete,

        total_hours=round(
            total_hours,
            2
        )
    )
@app.route("/admin/attendance/monthly/pdf")
def admin_monthly_attendance_pdf():

    # =========================================================
    # ADMIN ACCESS
    # =========================================================

    if not admin_required():
        return redirect(url_for("admin_login"))

    # =========================================================
    # SELECTED MONTH
    # =========================================================

    selected_month = (
        request.args.get("month", "").strip()
        or datetime.now().strftime("%Y-%m")
    )

    try:

        month_start = datetime.strptime(
            selected_month,
            "%Y-%m"
        ).date()

    except ValueError:

        selected_month = datetime.now().strftime("%Y-%m")

        month_start = datetime.strptime(
            selected_month,
            "%Y-%m"
        ).date()

    # =========================================================
    # NEXT MONTH
    # =========================================================

    if month_start.month == 12:

        next_month = month_start.replace(
            year=month_start.year + 1,
            month=1,
            day=1
        )

    else:

        next_month = month_start.replace(
            month=month_start.month + 1,
            day=1
        )

    month_end = next_month - timedelta(days=1)

    # =========================================================
    # WORKING DAYS
    # =========================================================

    working_days = []

    current_date = month_start

    while current_date < next_month:

        if current_date.weekday() < 5:

            working_days.append(current_date)

        current_date += timedelta(days=1)

    total_working_days = len(working_days)

    # =========================================================
    # DATABASE
    # =========================================================

    conn = get_db()

    workers = []
    attendance_rows = []
    settings = None

    try:

        with conn.cursor() as cur:

            # =================================================
            # COMPANY SETTINGS
            # =================================================

            cur.execute(
                """
                SELECT *
                FROM company_settings
                ORDER BY id ASC
                LIMIT 1
                """
            )

            settings = cur.fetchone()

            # =================================================
            # APPROVED STAFF
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    phone,
                    email,
                    position_applied

                FROM applications

                WHERE
                    status = 'Approved'
                    AND portal_active = TRUE

                ORDER BY
                    first_name ASC,
                    last_name ASC
                """
            )

            workers = cur.fetchall()

            # =================================================
            # ATTENDANCE
            # =================================================

            cur.execute(
                """
                SELECT
                    worker_id,
                    attendance_date,
                    clock_in,
                    clock_out,
                    total_hours,
                    status

                FROM attendance

                WHERE
                    attendance_date >= %s
                    AND attendance_date < %s

                ORDER BY
                    attendance_date ASC
                """,
                (
                    month_start,
                    next_month
                )
            )

            attendance_rows = cur.fetchall()

    except Exception:

        app.logger.exception(
            "Error preparing monthly attendance PDF"
        )

        flash(
            "Unable to generate monthly attendance PDF.",
            "error"
        )

        return redirect(
            url_for(
                "admin_monthly_attendance",
                month=selected_month
            )
        )

    finally:

        conn.close()

    # =========================================================
    # ATTENDANCE MAP
    # =========================================================

    attendance_map = {}

    for row in attendance_rows:

        attendance_map[
            (
                row["worker_id"],
                row["attendance_date"]
            )
        ] = row

    # =========================================================
    # BUILD REPORT DATA
    # =========================================================

    report_rows = []

    total_present = 0
    total_absent = 0
    total_late = 0
    total_incomplete = 0
    total_hours = 0

    for worker in workers:

        present = 0
        absent = 0
        late = 0
        incomplete = 0
        worker_hours = 0

        for day in working_days:

            attendance = attendance_map.get(
                (
                    worker["id"],
                    day
                )
            )

            if not attendance:

                absent += 1
                total_absent += 1

                continue

            clock_in = attendance["clock_in"]
            clock_out = attendance["clock_out"]

            hours = float(
                attendance["total_hours"] or 0
            )

            worker_hours += hours
            total_hours += hours

            if clock_in and clock_out:

                if (
                    attendance["status"]
                    and attendance["status"].lower() == "late"
                ):

                    late += 1
                    total_late += 1

                else:

                    present += 1
                    total_present += 1

            elif clock_in:

                incomplete += 1
                total_incomplete += 1

            else:

                absent += 1
                total_absent += 1

        # =====================================================
        # ATTENDANCE %
        # =====================================================

        if total_working_days:

            attendance_percentage = (
                (
                    present
                    + late
                )
                / total_working_days
            ) * 100

        else:

            attendance_percentage = 0

        report_rows.append({

            "application_number":
                worker["application_number"],

            "name":
                " ".join(
                    filter(
                        None,
                        [
                            worker["first_name"],
                            worker["middle_name"],
                            worker["last_name"]
                        ]
                    )
                ),

            "position":
                worker["position_applied"] or "—",

            "present":
                present,

            "late":
                late,

            "absent":
                absent,

            "incomplete":
                incomplete,

            "hours":
                round(
                    worker_hours,
                    2
                ),

            "percentage":
                round(
                    attendance_percentage,
                    1
                )

        })

    # =========================================================
    # PDF IMPORTS
    # =========================================================

    from io import BytesIO

    from reportlab.lib import colors

    from reportlab.lib.pagesizes import A4

    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle
    )

    from reportlab.lib.enums import (
        TA_CENTER,
        TA_LEFT
    )

    from reportlab.lib.units import mm

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        Image
    )

    # =========================================================
    # PDF BUFFER
    # =========================================================

    buffer = BytesIO()

    # =========================================================
    # DOCUMENT
    # =========================================================

    doc = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=12 * mm,

        leftMargin=12 * mm,

        topMargin=12 * mm,

        bottomMargin=15 * mm

    )

    # =========================================================
    # STYLES
    # =========================================================

    styles = getSampleStyleSheet()

    company_style = ParagraphStyle(

        "CompanyName",

        parent=styles["Heading1"],

        fontSize=16,

        leading=20,

        alignment=TA_CENTER,

        spaceAfter=3

    )

    address_style = ParagraphStyle(

        "CompanyAddress",

        parent=styles["Normal"],

        fontSize=8.5,

        leading=11,

        alignment=TA_CENTER

    )

    title_style = ParagraphStyle(

        "ReportTitle",

        parent=styles["Heading2"],

        fontSize=13,

        leading=16,

        alignment=TA_CENTER,

        spaceBefore=8,

        spaceAfter=3

    )

    subtitle_style = ParagraphStyle(

        "ReportSubtitle",

        parent=styles["Normal"],

        fontSize=8.5,

        leading=11,

        alignment=TA_CENTER,

        spaceAfter=10

    )

    normal_style = ParagraphStyle(

        "NormalSmall",

        parent=styles["Normal"],

        fontSize=7.5,

        leading=9

    )

    # =========================================================
    # STORY
    # =========================================================

    story = []

    # =========================================================
    # LOGO
    # =========================================================

    logo_path = None

    if settings and settings["logo"]:

        possible_logo = os.path.join(

            app.root_path,

            "static",

            "uploads",

            settings["logo"]

        )

        if os.path.exists(possible_logo):

            logo_path = possible_logo

    if logo_path:

        try:

            logo = Image(
                logo_path,
                width=24 * mm,
                height=24 * mm
            )

            logo.hAlign = "CENTER"

            story.append(logo)

            story.append(
                Spacer(
                    1,
                    3 * mm
                )
            )

        except Exception:

            app.logger.warning(
                "Unable to load company logo for PDF.",
                exc_info=True
            )

    # =========================================================
    # COMPANY INFORMATION
    # =========================================================

    company_name = (
        settings["company_name"]
        if settings
        and settings["company_name"]
        else "AV KING VET DRUG VENTURE"
    )

    company_address = (
        settings["company_address"]
        if settings
        and settings["company_address"]
        else ""
    )

    company_phone = (
        settings["company_phone"]
        if settings
        and settings["company_phone"]
        else ""
    )

    company_email = (
        settings["company_email"]
        if settings
        and settings["company_email"]
        else ""
    )

    story.append(
        Paragraph(
            str(company_name),
            company_style
        )
    )

    contact_line = " | ".join(
        filter(
            None,
            [
                str(company_address),
                str(company_phone),
                str(company_email)
            ]
        )
    )

    if contact_line:

        story.append(
            Paragraph(
                contact_line,
                address_style
            )
        )

    # =========================================================
    # TITLE
    # =========================================================

    story.append(
        Paragraph(
            "MONTHLY ATTENDANCE REPORT",
            title_style
        )
    )

    story.append(
        Paragraph(
            month_start.strftime("%B %Y"),
            subtitle_style
        )
    )

    # =========================================================
    # SUMMARY TABLE
    # =========================================================

    summary_data = [

        [
            "ACTIVE STAFF",
            "WORKING DAYS",
            "PRESENT",
            "LATE",
            "ABSENT",
            "INCOMPLETE",
            "TOTAL HOURS"
        ],

        [
            str(len(workers)),
            str(total_working_days),
            str(total_present),
            str(total_late),
            str(total_absent),
            str(total_incomplete),
            f"{total_hours:.2f}"
        ]

    ]

    summary_table = Table(
        summary_data,
        colWidths=[
            25 * mm,
            27 * mm,
            22 * mm,
            20 * mm,
            22 * mm,
            25 * mm,
            27 * mm
        ]
    )

    summary_table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#1f2937")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#d1d5db")
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                6
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                6
            )

        ])
    )

    story.append(summary_table)

    story.append(
        Spacer(
            1,
            7 * mm
        )
    )

    # =========================================================
    # EMPLOYEE TABLE
    # =========================================================

    table_data = [

        [
            "#",
            "Application No.",
            "Employee",
            "Position",
            "Present",
            "Late",
            "Absent",
            "Incomplete",
            "Hours",
            "Attendance"
        ]

    ]

    for index, row in enumerate(
        report_rows,
        start=1
    ):

        table_data.append([

            str(index),

            row["application_number"],

            Paragraph(
                row["name"],
                normal_style
            ),

            Paragraph(
                row["position"],
                normal_style
            ),

            str(row["present"]),

            str(row["late"]),

            str(row["absent"]),

            str(row["incomplete"]),

            f'{row["hours"]:.2f}',

            f'{row["percentage"]:.1f}%'

        ])

    employee_table = Table(

        table_data,

        repeatRows=1,

        colWidths=[

            8 * mm,

            27 * mm,

            37 * mm,

            30 * mm,

            14 * mm,

            12 * mm,

            14 * mm,

            18 * mm,

            17 * mm,

            20 * mm

        ]

    )

    employee_table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#111827")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, 0),
                6.5
            ),

            (
                "FONTSIZE",
                (0, 1),
                (-1, -1),
                6.8
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            (
                "ALIGN",
                (0, 0),
                (0, -1),
                "CENTER"
            ),

            (
                "ALIGN",
                (4, 1),
                (-1, -1),
                "CENTER"
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.35,
                colors.HexColor("#d1d5db")
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#f9fafb")
                ]
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                5
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                5
            )

        ])
    )

    story.append(employee_table)

    story.append(
        Spacer(
            1,
            8 * mm
        )
    )

    # =========================================================
    # FOOTER
    # =========================================================

    footer_text = (

        settings["footer_text"]

        if settings
        and settings["footer_text"]

        else "Your needs, Our Priority"

    )

    story.append(
        Paragraph(
            footer_text,
            address_style
        )
    )

    story.append(
        Spacer(
            1,
            2 * mm
        )
    )

    story.append(
        Paragraph(
            "Generated on "
            + datetime.now().strftime(
                "%d %B %Y at %I:%M %p"
            ),
            address_style
        )
    )

    # =========================================================
    # BUILD PDF
    # =========================================================

    doc.build(story)

    buffer.seek(0)

    # =========================================================
    # DOWNLOAD
    # =========================================================

    return send_file(

        buffer,

        mimetype="application/pdf",

        as_attachment=True,

        download_name=(
            "monthly_attendance_"
            + selected_month
            + ".pdf"
        )
    )

# =========================================================
# NORMALIZE DATABASE TIME
# =========================================================

from datetime import time


def normalize_db_time(value, default=None):
    """
    Convert a PostgreSQL time/datetime/string value
    into a Python datetime.time object.

    Supports:
    - datetime.time
    - datetime.datetime
    - strings such as:
        08:00
        08:00:00
        08:00 AM
        08:00:00 AM
    """

    # -----------------------------------------------------
    # Already a time object
    # -----------------------------------------------------

    if isinstance(value, time):
        return value


    # -----------------------------------------------------
    # Datetime object
    # -----------------------------------------------------

    if isinstance(value, datetime):
        return value.time()


    # -----------------------------------------------------
    # Empty database value
    # -----------------------------------------------------

    if value is None:

        return default


    # -----------------------------------------------------
    # Convert to string
    # -----------------------------------------------------

    value = str(value).strip()


    if not value:

        return default


    # -----------------------------------------------------
    # Try common time formats
    # -----------------------------------------------------

    formats = [
        "%H:%M:%S",
        "%H:%M",
        "%I:%M %p",
        "%I:%M:%S %p",
    ]


    for fmt in formats:

        try:

            return datetime.strptime(
                value,
                fmt
            ).time()

        except ValueError:

            continue


    # -----------------------------------------------------
    # Unable to understand database value
    # -----------------------------------------------------

    app.logger.warning(
        "Unable to normalize database time value: %r",
        value
    )

    return default

@app.route("/admin/fix-applicant-messages")
def fix_applicant_messages():

    # =========================================================
    # ADMIN AUTHENTICATION
    # =========================================================

    if not admin_required():
        return redirect(
            url_for("admin_login")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # CREATE TABLE IF IT DOES NOT EXIST
            # =================================================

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


            # =================================================
            # ADD INTERVIEW DATE
            # =================================================

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS interview_date DATE
                """
            )


            # =================================================
            # ADD INTERVIEW TIME
            # =================================================

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS interview_time TIME
                """
            )


            # =================================================
            # ADD INTERVIEW LOCATION
            # =================================================

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS interview_location VARCHAR(500)
                """
            )


            # =================================================
            # ENSURE OTHER COLUMNS EXIST
            # =================================================

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS message_type
                VARCHAR(30)
                NOT NULL DEFAULT 'message'
                """
            )


            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS subject
                VARCHAR(255)
                """
            )


            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS message
                TEXT
                """
            )


            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS is_read
                BOOLEAN
                NOT NULL DEFAULT FALSE
                """
            )


            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS created_at
                TIMESTAMP
                NOT NULL DEFAULT CURRENT_TIMESTAMP
                """
            )


            # =================================================
            # CREATE INDEXES
            # =================================================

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
                idx_applicant_messages_unread

                ON applicant_messages(
                    application_id,
                    is_read
                )
                """
            )


            # =================================================
            # COMMIT CHANGES
            # =================================================

            conn.commit()


            # =================================================
            # VERIFY COLUMNS
            # =================================================

            cur.execute(
                """
                SELECT
                    column_name

                FROM information_schema.columns

                WHERE table_schema = 'public'

                AND table_name = 'applicant_messages'

                ORDER BY ordinal_position
                """
            )

            columns = cur.fetchall()


            column_names = [
                row["column_name"]
                for row in columns
            ]


        # =====================================================
        # VERIFY REQUIRED COLUMNS
        # =====================================================

        required_columns = [
            "interview_date",
            "interview_time",
            "interview_location"
        ]


        missing_columns = [
            column
            for column in required_columns
            if column not in column_names
        ]


        if missing_columns:

            return (
                "Migration failed. Missing columns: "
                + ", ".join(missing_columns),
                500
            )


        return (
            """
            <h2>Applicant Messages Database Fixed</h2>

            <p>
                The applicant_messages table has been
                successfully updated.
            </p>

            <h3>Available columns:</h3>

            <ul>
                """
                + "".join(
                    f"<li>{column}</li>"
                    for column in column_names
                )
                + """
            </ul>

            <p>
                You can now return to the applicant portal.
            </p>
            """
        )


    except Exception as e:

        conn.rollback()

        app.logger.exception(
            "Error fixing applicant_messages table"
        )

        return (
            f"""
            <h2>Database Migration Failed</h2>

            <pre>{str(e)}</pre>
            """,
            500
        )


    finally:

        conn.close()
# ============================================================
# DAILY ATTENDANCE PDF
# ============================================================

@app.route("/admin/attendance/pdf")
def admin_attendance_pdf():

    # ---------------------------------------------------------
    # ADMIN ACCESS
    # ---------------------------------------------------------

    if not admin_required():
        return redirect(url_for("admin_login"))

    # ---------------------------------------------------------
    # SELECTED DATE
    # ---------------------------------------------------------

    selected_date = (
        request.args.get("date", "").strip()
        or datetime.now().strftime("%Y-%m-%d")
    )

    try:

        attendance_date = datetime.strptime(
            selected_date,
            "%Y-%m-%d"
        ).date()

    except ValueError:

        attendance_date = datetime.now().date()

        selected_date = (
            attendance_date.strftime("%Y-%m-%d")
        )

    # ---------------------------------------------------------
    # DATABASE
    # ---------------------------------------------------------

    conn = get_db()

    attendance_records = []
    absent_staff = []
    settings = None

    try:

        with conn.cursor() as cur:

            # =================================================
            # COMPANY SETTINGS
            # =================================================

            cur.execute(
                """
                SELECT
                    company_name,
                    company_email,
                    company_phone,
                    company_address,
                    footer_text,
                    logo

                FROM company_settings

                ORDER BY id ASC

                LIMIT 1
                """
            )

            settings = cur.fetchone()

            # =================================================
            # ATTENDANCE RECORDS
            # =================================================

            cur.execute(
                """
                SELECT
                    a.id,
                    a.worker_id,
                    a.attendance_date,
                    a.clock_in,
                    a.clock_out,
                    a.total_hours,
                    a.status,
                    a.clock_in_location_verified,
                    a.clock_out_location_verified,

                    ap.application_number,
                    ap.first_name,
                    ap.middle_name,
                    ap.last_name,
                    ap.phone,
                    ap.email,
                    ap.position_applied

                FROM attendance a

                INNER JOIN applications ap
                    ON ap.id = a.worker_id

                WHERE
                    a.attendance_date = %s

                AND ap.status = 'Approved'

                AND ap.portal_active = TRUE

                ORDER BY
                    ap.first_name ASC,
                    ap.last_name ASC
                """,
                (
                    attendance_date,
                )
            )

            attendance_records = cur.fetchall()

            # =================================================
            # ABSENT STAFF
            # =================================================

            cur.execute(
                """
                SELECT
                    ap.id,
                    ap.application_number,
                    ap.first_name,
                    ap.middle_name,
                    ap.last_name,
                    ap.phone,
                    ap.email,
                    ap.position_applied

                FROM applications ap

                WHERE
                    ap.status = 'Approved'

                AND ap.portal_active = TRUE

                AND NOT EXISTS (

                    SELECT 1

                    FROM attendance a

                    WHERE
                        a.worker_id = ap.id

                    AND a.attendance_date = %s
                )

                ORDER BY
                    ap.first_name ASC,
                    ap.last_name ASC
                """,
                (
                    attendance_date,
                )
            )

            absent_staff = cur.fetchall()

    except Exception:

        app.logger.exception(
            "Error generating daily attendance PDF"
        )

        flash(
            "Unable to generate daily attendance PDF.",
            "error"
        )

        return redirect(
            url_for(
                "admin_attendance",
                date=selected_date
            )
        )

    finally:

        conn.close()

    # ---------------------------------------------------------
    # CALCULATE SUMMARY
    # ---------------------------------------------------------

    total_staff = (
        len(attendance_records)
        + len(absent_staff)
    )

    present_count = 0
    clocked_in_count = 0
    completed_count = 0
    total_hours = 0

    for record in attendance_records:

        clock_in = record["clock_in"]
        clock_out = record["clock_out"]

        if clock_in:

            clocked_in_count += 1

            present_count += 1

        if clock_in and clock_out:

            completed_count += 1

        total_hours += float(
            record["total_hours"] or 0
        )

    absent_count = len(
        absent_staff
    )

    # ---------------------------------------------------------
    # REPORTLAB IMPORTS
    # ---------------------------------------------------------

    from io import BytesIO

    from reportlab.lib import colors

    from reportlab.lib.pagesizes import A4

    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle
    )

    from reportlab.lib.enums import TA_CENTER

    from reportlab.lib.units import mm

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        Image
    )

    # ---------------------------------------------------------
    # PDF BUFFER
    # ---------------------------------------------------------

    buffer = BytesIO()

    # ---------------------------------------------------------
    # DOCUMENT
    # ---------------------------------------------------------

    doc = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=10 * mm,

        leftMargin=10 * mm,

        topMargin=10 * mm,

        bottomMargin=14 * mm

    )

    # ---------------------------------------------------------
    # STYLES
    # ---------------------------------------------------------

    styles = getSampleStyleSheet()

    company_style = ParagraphStyle(

        "DailyCompanyName",

        parent=styles["Heading1"],

        fontSize=16,

        leading=19,

        alignment=TA_CENTER,

        spaceAfter=3

    )

    contact_style = ParagraphStyle(

        "DailyContact",

        parent=styles["Normal"],

        fontSize=7.5,

        leading=10,

        alignment=TA_CENTER

    )

    title_style = ParagraphStyle(

        "DailyTitle",

        parent=styles["Heading2"],

        fontSize=13,

        leading=16,

        alignment=TA_CENTER,

        spaceBefore=7,

        spaceAfter=3

    )

    subtitle_style = ParagraphStyle(

        "DailySubtitle",

        parent=styles["Normal"],

        fontSize=8,

        leading=10,

        alignment=TA_CENTER,

        spaceAfter=8

    )

    small_style = ParagraphStyle(

        "DailySmall",

        parent=styles["Normal"],

        fontSize=6.5,

        leading=8

    )

    # ---------------------------------------------------------
    # STORY
    # ---------------------------------------------------------

    story = []

    # ---------------------------------------------------------
    # LOGO
    # ---------------------------------------------------------

    logo_path = None

    if settings and settings["logo"]:

        possible_logo = os.path.join(

            app.root_path,

            "static",

            "uploads",

            settings["logo"]

        )

        if os.path.exists(
            possible_logo
        ):

            logo_path = possible_logo

    if logo_path:

        try:

            logo = Image(

                logo_path,

                width=20 * mm,

                height=20 * mm

            )

            logo.hAlign = "CENTER"

            story.append(
                logo
            )

            story.append(
                Spacer(
                    1,
                    2 * mm
                )
            )

        except Exception:

            app.logger.warning(
                "Unable to load daily attendance logo.",
                exc_info=True
            )

    # ---------------------------------------------------------
    # COMPANY INFORMATION
    # ---------------------------------------------------------

    company_name = (

        settings["company_name"]

        if settings
        and settings["company_name"]

        else "AV KING VET DRUG VENTURE"

    )

    company_address = (

        settings["company_address"]

        if settings
        and settings["company_address"]

        else ""

    )

    company_phone = (

        settings["company_phone"]

        if settings
        and settings["company_phone"]

        else ""

    )

    company_email = (

        settings["company_email"]

        if settings
        and settings["company_email"]

        else ""

    )

    story.append(
        Paragraph(
            str(company_name),
            company_style
        )
    )

    contact_line = " | ".join(
        filter(
            None,
            [
                str(company_address),
                str(company_phone),
                str(company_email)
            ]
        )
    )

    if contact_line:

        story.append(
            Paragraph(
                contact_line,
                contact_style
            )
        )

    # ---------------------------------------------------------
    # TITLE
    # ---------------------------------------------------------

    story.append(
        Paragraph(
            "DAILY ATTENDANCE REPORT",
            title_style
        )
    )

    story.append(
        Paragraph(
            attendance_date.strftime(
                "%A, %d %B %Y"
            ),
            subtitle_style
        )
    )

    # ---------------------------------------------------------
    # SUMMARY TABLE
    # ---------------------------------------------------------

    summary_data = [

        [
            "TOTAL STAFF",
            "PRESENT",
            "ABSENT",
            "CLOCKED IN",
            "COMPLETED",
            "TOTAL HOURS"
        ],

        [
            str(total_staff),
            str(present_count),
            str(absent_count),
            str(clocked_in_count),
            str(completed_count),
            f"{total_hours:.2f}"
        ]

    ]

    summary_table = Table(

        summary_data,

        colWidths=[

            30 * mm,
            25 * mm,
            25 * mm,
            30 * mm,
            30 * mm,
            35 * mm

        ]

    )

    summary_table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#1f2937")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER"
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#d1d5db")
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                6
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                6
            )

        ])
    )

    story.append(
        summary_table
    )

    story.append(
        Spacer(
            1,
            6 * mm
        )
    )

    # ---------------------------------------------------------
    # ATTENDANCE TABLE
    # ---------------------------------------------------------

    table_data = [

        [
            "#",
            "Application No.",
            "Employee",
            "Position",
            "Clock In",
            "Clock Out",
            "Hours",
            "Status"
        ]

    ]

    for index, record in enumerate(
        attendance_records,
        start=1
    ):

        clock_in_text = (

            record["clock_in"].strftime(
                "%I:%M %p"
            )

            if record["clock_in"]

            else "—"

        )

        clock_out_text = (

            record["clock_out"].strftime(
                "%I:%M %p"
            )

            if record["clock_out"]

            else "Still Clocked In"

        )

        employee_name = " ".join(
            filter(
                None,
                [
                    record["first_name"],
                    record["middle_name"],
                    record["last_name"]
                ]
            )
        )

        if record["clock_in"] and record["clock_out"]:

            status_text = "Completed"

        elif record["clock_in"]:

            status_text = "Clocked In"

        else:

            status_text = "Not Recorded"

        table_data.append([

            str(index),

            Paragraph(
                str(
                    record["application_number"]
                ),
                small_style
            ),

            Paragraph(
                employee_name,
                small_style
            ),

            Paragraph(
                str(
                    record["position_applied"]
                    or "—"
                ),
                small_style
            ),

            clock_in_text,

            clock_out_text,

            f'{float(record["total_hours"] or 0):.2f}',

            status_text

        ])

    # ---------------------------------------------------------
    # ABSENT STAFF
    # ---------------------------------------------------------

    for staff in absent_staff:

        employee_name = " ".join(
            filter(
                None,
                [
                    staff["first_name"],
                    staff["middle_name"],
                    staff["last_name"]
                ]
            )
        )

        table_data.append([

            str(
                len(table_data)
            ),

            Paragraph(
                str(
                    staff["application_number"]
                ),
                small_style
            ),

            Paragraph(
                employee_name,
                small_style
            ),

            Paragraph(
                str(
                    staff["position_applied"]
                    or "—"
                ),
                small_style
            ),

            "—",

            "—",

            "0.00",

            "Absent"

        ])

    # ---------------------------------------------------------
    # TABLE
    # ---------------------------------------------------------

    attendance_table = Table(

        table_data,

        repeatRows=1,

        colWidths=[

            8 * mm,
            27 * mm,
            39 * mm,
            29 * mm,
            20 * mm,
            27 * mm,
            17 * mm,
            20 * mm

        ]

    )

    attendance_table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#111827")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, 0),
                6.5
            ),

            (
                "FONTSIZE",
                (0, 1),
                (-1, -1),
                6.5
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            (
                "ALIGN",
                (0, 0),
                (0, -1),
                "CENTER"
            ),

            (
                "ALIGN",
                (4, 1),
                (-1, -1),
                "CENTER"
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.35,
                colors.HexColor("#d1d5db")
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#f9fafb")
                ]
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                4
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                4
            )

        ])
    )

    story.append(
        attendance_table
    )

    story.append(
        Spacer(
            1,
            7 * mm
        )
    )

    # ---------------------------------------------------------
    # FOOTER
    # ---------------------------------------------------------

    footer_text = (

        settings["footer_text"]

        if settings
        and settings["footer_text"]

        else "Your needs, Our Priority"

    )

    story.append(
        Paragraph(
            str(footer_text),
            contact_style
        )
    )

    story.append(
        Spacer(
            1,
            2 * mm
        )
    )

    story.append(
        Paragraph(
            "Generated on "
            + datetime.now().strftime(
                "%d %B %Y at %I:%M %p"
            ),
            contact_style
        )
    )

    # ---------------------------------------------------------
    # BUILD
    # ---------------------------------------------------------

    doc.build(
        story
    )

    buffer.seek(0)

    # ---------------------------------------------------------
    # DOWNLOAD
    # ---------------------------------------------------------

    return send_file(

        buffer,

        mimetype="application/pdf",

        as_attachment=True,

        download_name=(
            f"daily_attendance_"
            f"{selected_date}.pdf"
        )

    )

@app.route("/admin/attendance/monthly/export/excel")
def export_monthly_attendance_excel():

    # =========================================================
    # ADMIN ACCESS
    # =========================================================

    if not admin_required():
        return redirect(url_for("admin_login"))

    # =========================================================
    # FILTERS
    # =========================================================

    selected_month = (
        request.args.get("month", "").strip()
        or datetime.now().strftime("%Y-%m")
    )

    search = (
        request.args.get("search", "").strip()
    )

    # =========================================================
    # VALIDATE MONTH
    # =========================================================

    try:

        month_date = datetime.strptime(
            selected_month,
            "%Y-%m"
        )

    except ValueError:

        month_date = datetime.now()

        selected_month = month_date.strftime(
            "%Y-%m"
        )

    # =========================================================
    # MONTH RANGE
    # =========================================================

    month_start = month_date.replace(
        day=1
    )

    if month_date.month == 12:

        next_month = datetime(
            month_date.year + 1,
            1,
            1
        )

    else:

        next_month = datetime(
            month_date.year,
            month_date.month + 1,
            1
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # GET COMPANY INFORMATION
            # =================================================

            cur.execute(
                """
                SELECT
                    company_name,
                    company_email,
                    company_phone,
                    company_address

                FROM company_settings

                ORDER BY id ASC

                LIMIT 1
                """
            )

            company = cur.fetchone()

            company_name = (
                company["company_name"]
                if company
                else "AV KING VET DRUG VENTURE"
            )

            company_email = (
                company["company_email"]
                if company
                else ""
            )

            company_phone = (
                company["company_phone"]
                if company
                else ""
            )

            company_address = (
                company["company_address"]
                if company
                else ""
            )

            # =================================================
            # GET STAFF
            # =================================================

            worker_query = """
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    phone,
                    email,
                    position_applied

                FROM applications

                WHERE
                    status = 'Approved'
                    AND portal_active = TRUE
            """

            params = []

            if search:

                worker_query += """
                    AND (
                        application_number ILIKE %s
                        OR first_name ILIKE %s
                        OR middle_name ILIKE %s
                        OR last_name ILIKE %s
                        OR phone ILIKE %s
                        OR email ILIKE %s
                        OR position_applied ILIKE %s
                    )
                """

                search_value = f"%{search}%"

                params = [
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value
                ]

            worker_query += """
                ORDER BY
                    first_name ASC,
                    last_name ASC
            """

            cur.execute(
                worker_query,
                params
            )

            workers = cur.fetchall()

            # =================================================
            # GET ATTENDANCE
            # =================================================

            cur.execute(
                """
                SELECT
                    worker_id,
                    attendance_date,
                    clock_in,
                    clock_out,
                    total_hours,
                    status

                FROM attendance

                WHERE
                    attendance_date >= %s
                    AND attendance_date < %s

                ORDER BY attendance_date ASC
                """,
                (
                    month_start.strftime("%Y-%m-%d"),
                    next_month.strftime("%Y-%m-%d")
                )
            )

            attendance_rows = cur.fetchall()

    finally:

        conn.close()

    # =========================================================
    # ORGANIZE ATTENDANCE
    # =========================================================

    attendance_map = {}

    for row in attendance_rows:

        worker_id = row["worker_id"]

        attendance_map.setdefault(
            worker_id,
            []
        ).append(row)

    # =========================================================
    # CALCULATE WORKING DAYS
    # =========================================================

    working_days = 0

    current_day = month_start

    while current_day < next_month:

        if current_day.weekday() < 5:
            working_days += 1

        current_day += timedelta(days=1)

    # =========================================================
    # BUILD EXCEL DATA
    # =========================================================

    excel_rows = []

    for worker in workers:

        records = attendance_map.get(
            worker["id"],
            []
        )

        present_days = 0
        absent_days = 0
        late_days = 0
        incomplete_days = 0
        total_hours = 0

        for record in records:

            clock_in = record["clock_in"]
            clock_out = record["clock_out"]

            status = (
                str(record["status"] or "")
                .strip()
                .lower()
            )

            hours = float(
                record["total_hours"] or 0
            )

            total_hours += hours

            if (
                clock_in
                and not clock_out
            ):

                incomplete_days += 1

            elif status == "late":

                late_days += 1
                present_days += 1

            elif (
                clock_in
                and clock_out
            ):

                present_days += 1

            elif status == "absent":

                absent_days += 1

        # =====================================================
        # MISSING WORKING DAYS = ABSENT
        # =====================================================

        absent_days += max(
            working_days
            - present_days
            - incomplete_days
            - absent_days,
            0
        )

        # =====================================================
        # ATTENDANCE %
        # =====================================================

        if working_days:

            attendance_percentage = (
                (
                    present_days
                    + incomplete_days
                )
                / working_days
            ) * 100

        else:

            attendance_percentage = 0

        # =====================================================
        # EMPLOYEE NAME
        # =====================================================

        full_name = " ".join(
            part
            for part in [
                worker["first_name"],
                worker["middle_name"],
                worker["last_name"]
            ]
            if part
        )

        excel_rows.append({

            "Employee Name":
                full_name,

            "Application Number":
                worker["application_number"],

            "Position":
                worker["position_applied"] or "",

            "Phone":
                worker["phone"] or "",

            "Email":
                worker["email"] or "",

            "Working Days":
                working_days,

            "Present Days":
                present_days,

            "Absent Days":
                absent_days,

            "Late Days":
                late_days,

            "Incomplete Days":
                incomplete_days,

            "Total Hours":
                round(
                    total_hours,
                    2
                ),

            "Attendance %":
                round(
                    attendance_percentage,
                    1
                )
        })

    # =========================================================
    # DATAFRAME
    # =========================================================

    df = pd.DataFrame(
        excel_rows
    )

    # =========================================================
    # CREATE EXCEL FILE
    # =========================================================

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        # ---------------------------------------------
        # COMPANY HEADER
        # ---------------------------------------------

        header_data = pd.DataFrame({

            "A": [
                company_name,
                company_address,
                company_phone,
                company_email,
                "",
                f"MONTHLY ATTENDANCE REPORT — {selected_month}"
            ]

        })

        header_data.to_excel(
            writer,
            index=False,
            header=False,
            sheet_name="Attendance Report"
        )

        # ---------------------------------------------
        # ATTENDANCE TABLE
        # ---------------------------------------------

        start_row = len(header_data) + 2

        df.to_excel(
            writer,
            index=False,
            sheet_name="Attendance Report",
            startrow=start_row
        )

        worksheet = writer.book[
            "Attendance Report"
        ]

        # ---------------------------------------------
        # COLUMN WIDTHS
        # ---------------------------------------------

        widths = {

            "A": 28,
            "B": 20,
            "C": 25,
            "D": 18,
            "E": 32,
            "F": 16,
            "G": 16,
            "H": 16,
            "I": 14,
            "J": 18,
            "K": 16,
            "L": 16

        }

        for column, width in widths.items():

            worksheet.column_dimensions[
                column
            ].width = width

        # ---------------------------------------------
        # FREEZE TABLE HEADER
        # ---------------------------------------------

        worksheet.freeze_panes = (
            f"A{start_row + 2}"
        )

        # ---------------------------------------------
        # AUTO FILTER
        # ---------------------------------------------

        if len(df) > 0:

            first_row = start_row + 1

            last_row = (
                start_row
                + len(df)
                + 1
            )

            worksheet.auto_filter.ref = (
                f"A{first_row}:L{last_row}"
            )

    output.seek(0)

    # =========================================================
    # DOWNLOAD
    # =========================================================

    filename = (
        f"monthly_attendance_"
        f"{selected_month}.xlsx"
    )

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

# =========================================================
# ATTENDANCE STATUS PROCESSOR
# =========================================================

def process_attendance_status(
    attendance_date=None
):
    """
    Automatically creates Absent records for approved active
    applicants who did not clock in on a working day.

    Also updates existing attendance records to Present/Late/
    Incomplete according to the company attendance settings.
    """

    if attendance_date is None:
        attendance_date = datetime.now().date()

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # GET COMPANY ATTENDANCE SETTINGS
            # =================================================

            cur.execute(
                """
                SELECT
                    attendance_enabled,
                    clock_in_start,
                    clock_in_end,
                    clock_out_start,
                    clock_out_end,
                    late_after_minutes,
                    early_before_minutes

                FROM company_settings

                ORDER BY id ASC

                LIMIT 1
                """
            )

            settings = cur.fetchone()

            if not settings:
                return

            if not settings["attendance_enabled"]:
                return

            # =================================================
            # ONLY PROCESS WORKING DAYS
            # MONDAY = 0
            # SUNDAY = 6
            # =================================================

            if attendance_date.weekday() >= 5:
                return

            # =================================================
            # GET APPROVED ACTIVE APPLICANTS
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    application_number,
                    first_name,
                    last_name,
                    work_resumption_time,
                    work_grace_minutes

                FROM applications

                WHERE status = 'Approved'
                AND portal_active = TRUE
                """
            )

            workers = cur.fetchall()

            # =================================================
            # PROCESS EACH WORKER
            # =================================================

            for worker in workers:

                worker_id = worker["id"]

                # -------------------------------------------------
                # GET EXISTING ATTENDANCE
                # -------------------------------------------------

                cur.execute(
                    """
                    SELECT
                        id,
                        clock_in,
                        clock_out,
                        status,
                        total_hours

                    FROM attendance

                    WHERE worker_id = %s
                    AND attendance_date = %s

                    LIMIT 1
                    """,
                    (
                        worker_id,
                        attendance_date
                    )
                )

                attendance = cur.fetchone()

                # =================================================
                # NO ATTENDANCE = ABSENT
                # =================================================

                if not attendance:

                    # Only create Absent records for dates that
                    # have already passed.

                    today = datetime.now().date()

                    if attendance_date < today:

                        cur.execute(
                            """
                            INSERT INTO attendance
                            (
                                worker_id,
                                attendance_date,
                                status,
                                total_hours,
                                clock_in_location_verified,
                                clock_out_location_verified,
                                created_at,
                                updated_at
                            )

                            VALUES
                            (
                                %s,
                                %s,
                                'Absent',
                                0,
                                FALSE,
                                FALSE,
                                CURRENT_TIMESTAMP,
                                CURRENT_TIMESTAMP
                            )

                            ON CONFLICT
                            (worker_id, attendance_date)
                            DO NOTHING
                            """,
                            (
                                worker_id,
                                attendance_date
                            )
                        )

                    continue

                # =================================================
                # EXISTING ATTENDANCE
                # =================================================

                clock_in = attendance["clock_in"]
                clock_out = attendance["clock_out"]

                # -------------------------------------------------
                # NO CLOCK-IN
                # -------------------------------------------------

                if not clock_in:

                    cur.execute(
                        """
                        UPDATE attendance

                        SET
                            status = 'Absent',
                            total_hours = 0,
                            updated_at = CURRENT_TIMESTAMP

                        WHERE id = %s
                        """,
                        (
                            attendance["id"],
                        )
                    )

                    continue

                # =================================================
                # CALCULATE WORKING HOURS
                # =================================================

                total_hours = 0

                if clock_in and clock_out:

                    duration = (
                        clock_out - clock_in
                    )

                    total_seconds = (
                        duration.total_seconds()
                    )

                    if total_seconds > 0:

                        total_hours = round(
                            total_seconds / 3600,
                            2
                        )

                # =================================================
                # DETERMINE LATE STATUS
                # =================================================
                # =================================================
                # DETERMINE LATE STATUS USING WORKER'S OWN SCHEDULE
                # =================================================

                record_status = "Present"

                worker_resumption = normalize_db_time(
                    worker["work_resumption_time"],
                    settings["clock_in_end"]
                )

                try:
                    worker_grace = int(
                        worker["work_grace_minutes"]
                        if worker["work_grace_minutes"] is not None
                        else 15
                    )
                except (ValueError, TypeError):
                    worker_grace = 15

                worker_grace = max(
                    0,
                    min(worker_grace, 240)
                )

                worker_allowed_time = (
                    datetime.combine(
                        attendance_date,
                        worker_resumption
                    )
                    + timedelta(minutes=worker_grace)
                )

                if clock_in > worker_allowed_time:
                    record_status = "Late"
                # =================================================
                # UPDATE RECORD
                # =================================================

                cur.execute(
                    """
                    UPDATE attendance

                    SET
                        status = %s,
                        total_hours = %s,
                        updated_at = CURRENT_TIMESTAMP

                    WHERE id = %s
                    """,
                    (
                        record_status,
                        total_hours,
                        attendance["id"]
                    )
                )

        conn.commit()

    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error processing attendance status"
        )

        raise

    finally:

        conn.close()
# ============================================================
# MARK WHATSAPP NOTIFICATION AS SENT
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/whatsapp-sent",
    methods=["POST"]
)
def mark_whatsapp_notification_sent(application_id):

    if not admin_required():
        return redirect(url_for("admin_login"))

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    status
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (application_id,)
            )

            application = cur.fetchone()

            if not application:

                flash(
                    "Application not found.",
                    "error"
                )

                return redirect(
                    url_for("admin_applications")
                )


            if application["status"] != "Shortlisted":

                flash(
                    "Only shortlisted applicants can have "
                    "a shortlist notification recorded.",
                    "error"
                )

                return redirect(
                    url_for(
                        "admin_application_details",
                        application_id=application_id
                    )
                )


            cur.execute(
                """
                UPDATE applications

                SET
                    notification_sent = TRUE,

                    notification_sent_at =
                        CURRENT_TIMESTAMP,

                    updated_at =
                        CURRENT_TIMESTAMP

                WHERE id = %s
                """,
                (application_id,)
            )


        conn.commit()


    except Exception:

        conn.rollback()
        raise


    finally:

        conn.close()


    flash(
        "WhatsApp notification marked as sent.",
        "success"
    )


    return redirect(
        url_for(
            "admin_application_details",
            application_id=application_id
        )
    )
# ============================================================
# APPLICATION SUCCESS
# ============================================================

@app.route(
    "/application-success/<application_number>"
)
def application_success(
    application_number
):

    return render_template(
        "application_success.html",
        application_number=application_number
    )

# ============================================================
# APPLICANT AUTHENTICATION
# ============================================================

def applicant_required():

    return bool(
        session.get("applicant_id")
    )

# ============================================================
# APPLICANT PORTAL LOGIN
# ============================================================

# =========================================================
# APPLICANT LOGIN
# =========================================================
@app.route("/applicant/login", methods=["GET", "POST"])
def applicant_login():

    # =========================================================
    # GET COMPANY LOGO
    # =========================================================

    def get_company_logo():

        conn = get_db()

        try:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT logo
                    FROM company_settings
                    ORDER BY id ASC
                    LIMIT 1
                    """
                )

                row = cur.fetchone()

                if row and row["logo"]:
                    return str(row["logo"]).strip()

                return None

        except Exception:

            app.logger.exception(
                "Unable to load company logo."
            )

            return None

        finally:

            conn.close()

    # =========================================================
    # GET REQUEST
    # =========================================================

    if request.method == "GET":

        return render_template(
            "applicant_login.html",
            company_logo=get_company_logo()
        )

    # =========================================================
    # FORM DATA
    # =========================================================

    application_number = (
        request.form.get(
            "application_number",
            ""
        )
        .strip()
        .upper()
    )

    password = request.form.get(
        "password",
        ""
    )

    # =========================================================
    # VALIDATE INPUT
    # =========================================================

    if not application_number or not password:

        flash(
            "Please enter your application number and password.",
            "error"
        )

        return render_template(
            "applicant_login.html",
            company_logo=get_company_logo()
        )

    # =========================================================
    # FIND APPLICANT
    # =========================================================

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    application_number,
                    first_name,
                    last_name,
                    password_hash,
                    portal_active,
                    status
                FROM applications
                WHERE UPPER(application_number) = %s
                LIMIT 1
                """,
                (application_number,)
            )

            applicant = cur.fetchone()

    except Exception:

        app.logger.exception(
            "Error loading applicant during login."
        )

        flash(
            "Unable to process your login right now. Please try again.",
            "error"
        )

        return render_template(
            "applicant_login.html",
            company_logo=get_company_logo()
        )

    finally:

        conn.close()

    # =========================================================
    # APPLICANT NOT FOUND
    # =========================================================

    if not applicant:

        flash(
            "Invalid application number or password.",
            "error"
        )

        return render_template(
            "applicant_login.html",
            company_logo=get_company_logo()
        )

    # =========================================================
    # PORTAL DISABLED
    # =========================================================

    if not applicant["portal_active"]:

        flash(
            "Your applicant portal has been disabled.",
            "error"
        )

        return render_template(
            "applicant_login.html",
            company_logo=get_company_logo()
        )

    # =========================================================
    # PASSWORD NOT ACTIVATED
    # =========================================================

    if not applicant["password_hash"]:

        flash(
            "Your applicant portal account has not been activated yet.",
            "error"
        )

        return render_template(
            "applicant_login.html",
            company_logo=get_company_logo()
        )

    # =========================================================
    # CHECK PASSWORD
    # =========================================================

    try:

        password_valid = check_password_hash(
            applicant["password_hash"],
            password
        )

    except Exception:

        app.logger.exception(
            "Applicant password verification failed."
        )

        password_valid = False

    if not password_valid:

        flash(
            "Invalid application number or password.",
            "error"
        )

        return render_template(
            "applicant_login.html",
            company_logo=get_company_logo()
        )

    # =========================================================
    # LOGIN SUCCESS
    # =========================================================

    session.clear()

    session["applicant_logged_in"] = True

    session["applicant_id"] = applicant["id"]

    session["applicant_application_number"] = (
        applicant["application_number"]
    )

    session["applicant_name"] = (
        f"{applicant['first_name']} "
        f"{applicant['last_name']}"
    ).strip()

    # =========================================================
    # UPDATE LAST LOGIN
    # =========================================================

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE applications
                SET
                    last_login = CURRENT_TIMESTAMP,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                """,
                (applicant["id"],)
            )

        conn.commit()

    except Exception:

        conn.rollback()

        app.logger.exception(
            "Unable to update applicant last login."
        )

    finally:

        conn.close()

    # =========================================================
    # REDIRECT TO APPLICANT PORTAL
    # =========================================================

    return redirect(
        url_for("applicant_portal")
    )



# ============================================================
# APPLICANT LOGOUT
# ============================================================

@app.route("/applicant/logout")
def applicant_logout():

    session.pop(
        "applicant_id",
        None
    )

    session.pop(
        "applicant_application_number",
        None
    )

    session.pop(
        "applicant_name",
        None
    )

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(
        url_for("applicant_login")
    )

# ============================================================
# ADMIN - APPLICANT COMMUNICATION
# ============================================================

@app.route(
    "/admin/applicant-communication",
    methods=["GET", "POST"]
)
def admin_applicant_communication():

    # --------------------------------------------------------
    # ADMIN AUTHENTICATION
    # --------------------------------------------------------

    if not admin_required():
        return redirect(
            url_for("admin_login")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # SEND MESSAGE / INTERVIEW
            # =================================================

            if request.method == "POST":

                application_id = (
                    request.form.get(
                        "application_id",
                        ""
                    ).strip()
                )

                message_type = (
                    request.form.get(
                        "message_type",
                        "message"
                    ).strip().lower()
                )

                subject = (
                    request.form.get(
                        "subject",
                        ""
                    ).strip()
                )

                message = (
                    request.form.get(
                        "message",
                        ""
                    ).strip()
                )

                interview_date = (
                    request.form.get(
                        "interview_date",
                        ""
                    ).strip()
                )

                interview_time = (
                    request.form.get(
                        "interview_time",
                        ""
                    ).strip()
                )

                interview_location = (
                    request.form.get(
                        "interview_location",
                        ""
                    ).strip()
                )


                # =================================================
                # VALIDATE APPLICATION
                # =================================================

                try:

                    application_id = int(
                        application_id
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    flash(
                        "Please select a valid applicant.",
                        "error"
                    )

                    return redirect(
                        url_for(
                            "admin_applicant_communication"
                        )
                    )


                # =================================================
                # VALIDATE MESSAGE TYPE
                # =================================================

                if message_type not in [
                    "message",
                    "interview"
                ]:

                    message_type = "message"


                # =================================================
                # CHECK APPLICANT
                # =================================================

                cur.execute(
                    """
                    SELECT
                        id,
                        application_number,
                        first_name,
                        middle_name,
                        last_name,
                        email,
                        phone
                    FROM applications
                    WHERE id = %s
                    LIMIT 1
                    """,
                    (
                        application_id,
                    )
                )

                applicant = cur.fetchone()


                if not applicant:

                    flash(
                        "Applicant not found.",
                        "error"
                    )

                    return redirect(
                        url_for(
                            "admin_applicant_communication"
                        )
                    )


                # =================================================
                # MESSAGE VALIDATION
                # =================================================

                if not message:

                    flash(
                        "Please enter a message.",
                        "error"
                    )

                    return redirect(
                        url_for(
                            "admin_applicant_communication"
                        )
                    )


                # =================================================
                # INTERVIEW VALIDATION
                # =================================================

                if message_type == "interview":

                    if not interview_date:

                        flash(
                            "Please select the interview date.",
                            "error"
                        )

                        return redirect(
                            url_for(
                                "admin_applicant_communication"
                            )
                        )


                    if not interview_time:

                        flash(
                            "Please select the interview time.",
                            "error"
                        )

                        return redirect(
                            url_for(
                                "admin_applicant_communication"
                            )
                        )


                    if not interview_location:

                        flash(
                            "Please enter the interview location.",
                            "error"
                        )

                        return redirect(
                            url_for(
                                "admin_applicant_communication"
                            )
                        )


                    # ---------------------------------------------
                    # VALIDATE DATE
                    # ---------------------------------------------

                    try:

                        datetime.strptime(
                            interview_date,
                            "%Y-%m-%d"
                        )

                    except ValueError:

                        flash(
                            "Invalid interview date.",
                            "error"
                        )

                        return redirect(
                            url_for(
                                "admin_applicant_communication"
                            )
                        )


                    # ---------------------------------------------
                    # VALIDATE TIME
                    # ---------------------------------------------

                    try:

                        datetime.strptime(
                            interview_time,
                            "%H:%M"
                        )

                    except ValueError:

                        flash(
                            "Invalid interview time.",
                            "error"
                        )

                        return redirect(
                            url_for(
                                "admin_applicant_communication"
                            )
                        )


                    if not subject:

                        subject = (
                            "Interview Invitation"
                        )


                else:

                    # ------------------------------------------------
                    # NORMAL MESSAGE
                    # ------------------------------------------------

                    if not subject:

                        subject = (
                            "Application Update"
                        )

                    interview_date = None
                    interview_time = None
                    interview_location = None


                # =================================================
                # INSERT COMMUNICATION
                # =================================================

                cur.execute(
                    """
                    INSERT INTO applicant_messages
                    (
                        application_id,
                        message_type,
                        subject,
                        message,
                        interview_date,
                        interview_time,
                        interview_location,
                        is_read,
                        created_at
                    )
                    VALUES
                    (
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        FALSE,
                        CURRENT_TIMESTAMP
                    )
                    """,
                    (
                        application_id,
                        message_type,
                        subject,
                        message,
                        interview_date or None,
                        interview_time or None,
                        interview_location or None
                    )
                )


                conn.commit()


                # =================================================
                # SUCCESS
                # =================================================

                flash(
                    f"Communication sent successfully to "
                    f"{applicant['first_name']} "
                    f"{applicant['last_name']}.",
                    "success"
                )

                return redirect(
                    url_for(
                        "admin_applicant_communication"
                    )
                )


            # =================================================
            # GET APPLICANTS
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    email,
                    phone,
                    position_applied,
                    application_status
                FROM applications
                ORDER BY created_at DESC, id DESC
                """
            )

            applicants = cur.fetchall()


            # =================================================
            # RECENT COMMUNICATIONS
            # =================================================

            cur.execute(
                """
                SELECT
                    am.id,
                    am.application_id,
                    am.message_type,
                    am.subject,
                    am.message,
                    am.interview_date,
                    am.interview_time,
                    am.interview_location,
                    am.is_read,
                    am.created_at,

                    a.application_number,
                    a.first_name,
                    a.middle_name,
                    a.last_name

                FROM applicant_messages am

                INNER JOIN applications a
                    ON a.id = am.application_id

                ORDER BY
                    am.created_at DESC,
                    am.id DESC

                LIMIT 100
                """
            )

            communications = cur.fetchall()


    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error managing applicant communication"
        )

        flash(
            "Unable to process applicant communication.",
            "error"
        )

        applicants = []
        communications = []


    finally:

        conn.close()


    return render_template(
        "admin_applicant_communication.html",
        applicants=applicants,
        communications=communications
    )


# ============================================================
# WORKER ID CARD PDF GENERATION
# ============================================================

def _load_id_card_image(image_value, width, height):

    if not image_value:
        return None

    try:
        image_value = str(image_value).strip()

        if image_value.startswith(("http://", "https://")):
            response = requests.get(image_value, timeout=10)
            response.raise_for_status()
            image_source = BytesIO(response.content)

        else:
            safe_name = os.path.basename(image_value)

            image_path = os.path.join(
                app.root_path,
                "static",
                "uploads",
                safe_name
            )

            if not os.path.isfile(image_path):
                return None

            image_source = image_path

        return Image(
            image_source,
            width=width,
            height=height,
            kind="proportional"
        )

    except Exception:
        app.logger.warning(
            "Unable to load ID card image.",
            exc_info=True
        )
        return None



def build_worker_id_card_pdf(application_id):
    """Generate exactly two pages: front and back of the worker ID card."""

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""

                SELECT a.*,
                       cs.company_name,
                       cs.company_address,
                       cs.company_phone,
                       cs.company_email,
                       cs.logo AS company_logo,
                       cs.signature_url AS authorised_signature
                FROM applications a
                LEFT JOIN (
                    SELECT company_name,
                           company_address,
                           company_phone,
                           company_email,
                           logo,
                           signature_url
                    FROM company_settings
                    ORDER BY id DESC
                    LIMIT 1
                ) cs ON TRUE
                WHERE a.id = %s
                LIMIT 1

            """, (application_id,))

            application = cur.fetchone()

            if not application:
                return None, None

            if str(application.get("status") or "").strip().lower() != "approved":
                return None, application

            if not application.get("worker_id"):
                cur.execute("""
                    UPDATE applications
                    SET worker_id = COALESCE(
                            worker_id,
                            'WK-' || TO_CHAR(CURRENT_DATE, 'YYYY')
                            || '-' || LPAD(id::TEXT, 6, '0')
                        ),
                        worker_id_issued_at = COALESCE(
                            worker_id_issued_at,
                            CURRENT_TIMESTAMP
                        ),
                        department = COALESCE(
                            NULLIF(BTRIM(department), ''),
                            position_applied
                        )
                    WHERE id = %s
                    RETURNING worker_id,
                              worker_id_issued_at,
                              department
                """, (application_id,))

                issued = cur.fetchone()

                if issued:
                    application["worker_id"] = issued["worker_id"]
                    application["worker_id_issued_at"] = issued["worker_id_issued_at"]
                    application["department"] = issued["department"]

                conn.commit()

    finally:
        conn.close()

    application_number = application.get("application_number") or ""

    if not application_number:
        raise RuntimeError("Application number could not be found.")

    company_name = application.get("company_name") or COMPANY_NAME
    company_address = application.get("company_address") or COMPANY_ADDRESS
    company_phone = application.get("company_phone") or COMPANY_PHONE
    company_email = application.get("company_email") or COMPANY_EMAIL

    company_logo = application.get("company_logo")

    full_name = " ".join(
        str(value).strip()
        for value in (
            application.get("first_name"),
            application.get("middle_name"),
            application.get("last_name")
        )
        if value and str(value).strip()
    ) or "Staff Member"

    position = application.get("position_applied") or "Staff"
    department = application.get("department") or position

    issued_at = application.get("worker_id_issued_at")

    if issued_at and hasattr(issued_at, "strftime"):
        issued_date = issued_at.strftime("%d %b %Y")
    else:
        issued_date = datetime.now().strftime("%d %b %Y")

    logo = _load_id_card_image(
        company_logo,
        9 * mm,
        9 * mm
    )

    photo = _load_id_card_image(
        application.get("passport_url") or application.get("passport_filename"),
        20 * mm,
        25 * mm
    )

    watermark = None

    try:
        if company_logo:
            value = str(company_logo).strip()

            if value.startswith(("http://", "https://")):
                response = requests.get(value, timeout=10)
                response.raise_for_status()
                watermark = ImageReader(BytesIO(response.content))

            else:
                path = os.path.join(
                    app.root_path,
                    "static",
                    "uploads",
                    os.path.basename(value)
                )

                if os.path.isfile(path):
                    watermark = ImageReader(path)

    except Exception:
        app.logger.warning(
            "Unable to load ID card watermark.",
            exc_info=True
        )

    # FIXED CARD SIZE
    width = 86 * mm
    height = 54 * mm

    green = colors.HexColor("#006B3C")
    dark = colors.HexColor("#173D27")
    mid = colors.HexColor("#38734D")
    pale = colors.HexColor("#E8F5E9")
    border = colors.HexColor("#C8E6C9")

    buffer = BytesIO()

    pdf = pdfcanvas.Canvas(
        buffer,
        pagesize=(width, height)
    )

    pdf.setTitle(
        f"{application_number} Worker ID Card"
    )

    # =====================================================
    # BACKGROUND AND WATERMARK
    # =====================================================

    def background():

        pdf.setFillColor(colors.white)

        pdf.rect(
            0,
            0,
            width,
            height,
            fill=1,
            stroke=0
        )

        pdf.setStrokeColor(green)
        pdf.setLineWidth(1)

        pdf.roundRect(
            1.5 * mm,
            1.5 * mm,
            width - 3 * mm,
            height - 3 * mm,
            2 * mm,
            fill=0,
            stroke=1
        )

        if watermark:
            pdf.saveState()

            try:
                pdf.setFillAlpha(0.09)

                pdf.drawImage(
                    watermark,
                    width / 2 - 14 * mm,
                    height / 2 - 14 * mm,
                    width=28 * mm,
                    height=28 * mm,
                    preserveAspectRatio=True,
                    mask="auto"
                )

            except Exception:
                pass

            pdf.restoreState()

    # =====================================================
    # PARAGRAPH HELPER
    # =====================================================

    def para(text, style, x, top, max_width):

        item = Paragraph(text, style)

        _, paragraph_height = item.wrap(
            max_width,
            height
        )

        item.drawOn(
            pdf,
            x,
            top - paragraph_height
        )

        return paragraph_height

    # =====================================================
    # IMAGE HELPER
    # =====================================================

    def image_or_placeholder(item, x, y, w, h, label):

        if item:

            item.wrapOn(pdf, w, h)

            item.drawOn(
                pdf,
                x,
                y
            )

        else:

            pdf.setFillColor(pale)
            pdf.setStrokeColor(border)

            pdf.roundRect(
                x,
                y,
                w,
                h,
                1 * mm,
                fill=1,
                stroke=1
            )

            pdf.setFillColor(mid)
            pdf.setFont("Helvetica-Bold", 6)

            pdf.drawCentredString(
                x + w / 2,
                y + h / 2 - 2,
                label
            )

    # =====================================================
    # PAGE 1: FRONT OF ID CARD
    # =====================================================

    background()

    hx = 3 * mm
    hy = height - 13.5 * mm
    hw = width - 6 * mm
    hh = 10.5 * mm

    pdf.setFillColor(green)

    pdf.roundRect(
        hx,
        hy,
        hw,
        hh,
        1 * mm,
        fill=1,
        stroke=0
    )

    image_or_placeholder(
        logo,
        4.5 * mm,
        hy + 0.7 * mm,
        9 * mm,
        9 * mm,
        "AV"
    )

    company_style = ParagraphStyle(
        "FrontCompany",
        fontName="Helvetica-Bold",
        fontSize=7,
        leading=8,
        textColor=colors.white
    )

    address_style = ParagraphStyle(
        "FrontAddress",
        fontName="Helvetica",
        fontSize=4.2,
        leading=5,
        textColor=pale
    )

    para(
        escape(str(company_name)),
        company_style,
        15 * mm,
        hy + 8.2 * mm,
        67 * mm
    )

    para(
        escape(str(company_address)),
        address_style,
        15 * mm,
        hy + 4.5 * mm,
        67 * mm
    )

    name_style = ParagraphStyle(
        "FrontName",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=9,
        textColor=dark
    )

    label_style = ParagraphStyle(
        "FrontLabel",
        fontName="Helvetica-Bold",
        fontSize=4.5,
        leading=5,
        textColor=mid
    )

    value_style = ParagraphStyle(
        "FrontValue",
        fontName="Helvetica-Bold",
        fontSize=5.6,
        leading=6.3,
        textColor=dark
    )

    x = 5 * mm
    y = height - 16 * mm
    text_width = 51 * mm

    y -= para(
        escape(full_name),
        name_style,
        x,
        y,
        text_width
    ) + 1 * mm

    for label, value in (
        ("APPLICATION NUMBER", application_number),
        ("POSITION", position),
        ("DEPARTMENT", department),
        ("DATE ISSUED", issued_date)
    ):

        y -= para(
            label,
            label_style,
            x,
            y,
            text_width
        ) + 0.1 * mm

        y -= para(
            escape(str(value)),
            value_style,
            x,
            y,
            text_width
        ) + 0.9 * mm

    # WORKER PASSPORT PHOTOGRAPH

    pdf.setStrokeColor(border)

    pdf.roundRect(
        60.4 * mm,
        13.4 * mm,
        21.2 * mm,
        26.2 * mm,
        1 * mm,
        fill=0,
        stroke=1
    )

    image_or_placeholder(
        photo,
        61 * mm,
        14 * mm,
        20 * mm,
        25 * mm,
        "PHOTO"
    )


    # =====================================================
    # PROFESSIONAL AUTHORISED SIGNATURE
    # =====================================================

    signature_url = application.get("authorised_signature")

    if signature_url:
        try:
            signature_response = requests.get(
                signature_url,
                timeout=15
            )
            signature_response.raise_for_status()

            # Open the original signature image
            original_signature = PILImage.open(
                BytesIO(signature_response.content)
            ).convert("RGB")

            # Remove the grey/white background and retain
            # the blue signature strokes.
            cleaned_pixels = []

            for red, green_channel, blue in original_signature.getdata():

                blue_strength = blue - max(
                    red,
                    green_channel
                )

                alpha = max(
                    0,
                    min(255, int((blue_strength - 8) * 6))
                )

                cleaned_pixels.append(
                    (20, 45, 75, alpha)
                )

            transparent_signature = PILImage.new(
                "RGBA",
                original_signature.size,
                (255, 255, 255, 0)
            )

            transparent_signature.putdata(cleaned_pixels)

            # Remove empty transparent space around signature
            signature_bounds = transparent_signature.getbbox()

            if signature_bounds:
                transparent_signature = (
                    transparent_signature.crop(signature_bounds)
                )

                signature_image = ImageReader(
                    transparent_signature
                )

                # Place signature neatly above the line
                pdf.drawImage(
                    signature_image,
                    3.5 * mm,
                    6.2 * mm,
                    width=25 * mm,
                    height=6 * mm,
                    preserveAspectRatio=True,
                    anchor="c",
                    mask="auto"
                )

        except Exception:
            app.logger.exception(
                "Unable to process authorised signature."
            )

    # Professional signature line
    pdf.setStrokeColor(mid)
    pdf.setLineWidth(0.35)

    pdf.line(
        3.5 * mm,
        5.7 * mm,
        31.5 * mm,
        5.7 * mm
    )

    # Signature title
    pdf.setFillColor(mid)
    pdf.setFont("Helvetica-Bold", 4)

    pdf.drawString(
        3.5 * mm,
        3.2 * mm,
        "AUTHORISED SIGNATURE"
    )

    # Official card footer
    pdf.setFont("Helvetica-Bold", 4.5)

    pdf.drawRightString(
        width - 5 * mm,
        5.5 * mm,
        "OFFICIAL STAFF IDENTIFICATION CARD"
    )
    # END PAGE ONE
    pdf.showPage()

    # =====================================================
    # PAGE 2: BACK OF ID CARD
    # =====================================================

    background()

    by = height - 12.5 * mm

    pdf.setFillColor(green)

    pdf.roundRect(
        3 * mm,
        by,
        width - 6 * mm,
        9.5 * mm,
        1 * mm,
        fill=1,
        stroke=0
    )

    title_style = ParagraphStyle(
        "BackTitle",
        fontName="Helvetica-Bold",
        fontSize=7,
        leading=8,
        alignment=TA_CENTER,
        textColor=colors.white
    )

    sub_style = ParagraphStyle(
        "BackSub",
        fontName="Helvetica",
        fontSize=4.1,
        leading=5,
        alignment=TA_CENTER,
        textColor=pale
    )

    para(
        escape(str(company_name)).upper(),
        title_style,
        5 * mm,
        by + 7.2 * mm,
        width - 10 * mm
    )

    para(
        "OFFICIAL STAFF IDENTIFICATION | COMPANY CONTACT",
        sub_style,
        5 * mm,
        by + 3.5 * mm,
        width - 10 * mm
    )

    # COMPANY PHONE NUMBER

    py = 29.5 * mm

    pdf.setFillColor(pale)
    pdf.setStrokeColor(colors.HexColor("#81C784"))

    pdf.roundRect(
        5 * mm,
        py,
        width - 10 * mm,
        9.5 * mm,
        1 * mm,
        fill=1,
        stroke=1
    )

    phone_label = ParagraphStyle(
        "PhoneLabel",
        fontName="Helvetica-Bold",
        fontSize=4.4,
        leading=5,
        alignment=TA_CENTER,
        textColor=mid
    )

    phone_value = ParagraphStyle(
        "PhoneValue",
        fontName="Helvetica-Bold",
        fontSize=7.2,
        leading=8,
        alignment=TA_CENTER,
        textColor=green
    )

    para(
        "COMPANY PHONE NUMBER",
        phone_label,
        7 * mm,
        py + 8 * mm,
        width - 14 * mm
    )

    para(
        escape(str(company_phone or "Not provided")),
        phone_value,
        7 * mm,
        py + 4.5 * mm,
        width - 14 * mm
    )

    # INFORMATION AND CARDHOLDER NOTICE

    px = 4.5 * mm
    pbottom = 7.5 * mm
    pw = width - 9 * mm
    ph = 20.5 * mm

    pdf.setFillColor(colors.white)
    pdf.setStrokeColor(border)

    pdf.roundRect(
        px,
        pbottom,
        pw,
        ph,
        1 * mm,
        fill=1,
        stroke=1
    )

    divider = px + pw * 0.48

    pdf.line(
        divider,
        pbottom + 1.5 * mm,
        divider,
        pbottom + ph - 1.5 * mm
    )

    heading = ParagraphStyle(
        "BackHeading",
        fontName="Helvetica-Bold",
        fontSize=5,
        leading=6,
        textColor=green
    )

    body = ParagraphStyle(
        "BackBody",
        fontName="Helvetica",
        fontSize=4.35,
        leading=5.5,
        textColor=dark
    )

    lx = px + 1.5 * mm
    lw = divider - px - 3 * mm

    rx = divider + 1.5 * mm
    rw = px + pw - divider - 3 * mm

    cy = pbottom + ph - 2 * mm

    cy -= para(
        "COMPANY INFORMATION",
        heading,
        lx,
        cy,
        lw
    ) + 0.8 * mm

    cy -= para(
        "Email: " + escape(str(company_email or "Not provided")),
        body,
        lx,
        cy,
        lw
    ) + 0.8 * mm

    para(
        "Address: " + escape(str(company_address or "Not provided")),
        body,
        lx,
        cy,
        lw
    )

    ry = pbottom + ph - 2 * mm

    ry -= para(
        "CARD HOLDER NOTICE",
        heading,
        rx,
        ry,
        rw
    ) + 0.8 * mm

    ry -= para(
        "This card is issued to the staff member named on the front for official identification while performing authorised duties.",
        body,
        rx,
        ry,
        rw
    ) + 0.8 * mm

    para(
        "This card remains company property and must be returned when employment ends or when Management requests it. If found, please return it to the company.",
        body,
        rx,
        ry,
        rw
    )

    back_footer = ParagraphStyle(
        "BackFooter",
        fontName="Helvetica-Bold",
        fontSize=4,
        leading=4.8,
        alignment=TA_CENTER,
        textColor=mid
    )

    para(
        "IF FOUND, PLEASE CONTACT: " + escape(str(company_phone or "Company")),
        back_footer,
        5 * mm,
        5.8 * mm,
        width - 10 * mm
    )

    # END PAGE TWO
    # Only two pages are created.
    pdf.showPage()

    pdf.save()

    buffer.seek(0)

    return buffer, application


# ============================================================
# APPLICANT: VIEW / DOWNLOAD OWN WORKER ID CARD
# ============================================================

@app.route("/applicant/id-card")
def applicant_worker_id_card():

    applicant_id = session.get("applicant_id")

    if not applicant_id:
        return redirect(url_for("applicant_login"))

    try:

        pdf_buffer, application = build_worker_id_card_pdf(
            applicant_id
        )

        if application is None:
            flash(
                "Your worker record could not be found.",
                "error"
            )
            return redirect(url_for("applicant_portal"))

        if str(application.get("status") or "").strip().lower() != "approved":
            flash(
                "Your ID card will be available after approval.",
                "warning"
            )
            return redirect(url_for("applicant_portal"))

        if not application.get("portal_active", True):
            flash(
                "Your applicant portal has been disabled.",
                "error"
            )
            return redirect(url_for("applicant_login"))

        filename = (
            f"{application['application_number']}_ID_Card.pdf"
        )

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=(request.args.get("download") == "1"),
            download_name=filename
        )

    except Exception:

        app.logger.exception(
            "Unable to generate applicant worker ID card."
        )

        flash(
            "Unable to generate your ID card at this time.",
            "error"
        )

        return redirect(url_for("applicant_portal"))


# ============================================================
# ADMIN: VIEW / DOWNLOAD / REPRINT WORKER ID CARD
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/id-card"
)
def admin_worker_id_card(application_id):

    if not admin_required():
        return redirect(url_for("admin_login"))

    try:

        pdf_buffer, application = build_worker_id_card_pdf(
            application_id
        )

        if application is None:
            flash(
                "Worker record could not be found.",
                "error"
            )
            return redirect(url_for("admin_applications"))

        if str(application.get("status") or "").strip().lower() != "approved":
            flash(
                "Only approved workers can have an ID card.",
                "warning"
            )

            return redirect(url_for(
                "admin_application_details",
                application_id=application_id
            ))

        filename = (
            f"{application['worker_id']}_ID_Card.pdf"
        )

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=(request.args.get("download") == "1"),
            download_name=filename
        )

    except Exception:

        app.logger.exception(
            "Unable to generate admin worker ID card."
        )

        flash(
            "Unable to generate this worker's ID card.",
            "error"
        )

        return redirect(url_for(
            "admin_application_details",
            application_id=application_id
        ))




# ============================================================
# APPLICANT PORTAL
# ============================================================
@app.route("/applicant/portal")
def applicant_portal():

    # =========================================================
    # CHECK APPLICANT LOGIN
    # =========================================================

    applicant_id = session.get("applicant_id")

    if not applicant_id:
        return redirect(
            url_for("applicant_login")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # ENSURE APPLICANT MESSAGES TABLE EXISTS
            # =================================================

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


            # =================================================
            # DATABASE MIGRATIONS
            # =================================================

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS interview_date DATE
                """
            )

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS interview_time TIME
                """
            )

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS interview_location
                VARCHAR(500)
                """
            )

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS message_type
                VARCHAR(30)
                NOT NULL DEFAULT 'message'
                """
            )

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS subject
                VARCHAR(255)
                """
            )

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS message
                TEXT
                """
            )

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS is_read
                BOOLEAN
                NOT NULL DEFAULT FALSE
                """
            )

            cur.execute(
                """
                ALTER TABLE applicant_messages
                ADD COLUMN IF NOT EXISTS created_at
                TIMESTAMP
                NOT NULL DEFAULT CURRENT_TIMESTAMP
                """
            )


            # =================================================
            # CREATE INDEXES
            # =================================================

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
                idx_applicant_messages_unread

                ON applicant_messages(
                    application_id,
                    is_read
                )
                """
            )


            # =================================================
            # COMMIT MIGRATIONS
            # =================================================

            conn.commit()


            # =================================================
            # GET APPLICANT APPLICATION
            # =================================================

            cur.execute(
                """
                SELECT *
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (
                    applicant_id,
                )
            )

            application = cur.fetchone()


            # =================================================
            # APPLICATION NOT FOUND
            # =================================================

            if not application:

                session.pop(
                    "applicant_id",
                    None
                )

                session.pop(
                    "applicant_application_id",
                    None
                )

                session.pop(
                    "applicant_unread_count",
                    None
                )

                flash(
                    "Application account not found. "
                    "Please log in again.",
                    "error"
                )

                return redirect(
                    url_for("applicant_login")
                )


            # =================================================
            # PASSPORT IMAGE
            #
            # NEW SYSTEM:
            #     passport_url = Cloudinary URL
            #
            # OLD SYSTEM:
            #     passport_filename = local filename
            #
            # Cloudinary is always preferred.
            # =================================================

            passport_url = None

            try:

                # -------------------------------------------------
                # NEW CLOUDINARY PASSPORT
                # -------------------------------------------------

                if "passport_url" in application:

                    passport_url = (
                        application["passport_url"]
                        or ""
                    ).strip()


                # -------------------------------------------------
                # FALLBACK TO OLD LOCAL PASSPORT
                # -------------------------------------------------

                if not passport_url:

                    passport_filename = (
                        application["passport_filename"]
                        if "passport_filename" in application
                        else None
                    )

                    if passport_filename:

                        passport_filename = str(
                            passport_filename
                        ).strip()


                        # -----------------------------------------
                        # Already a URL
                        # -----------------------------------------

                        if (
                            passport_filename.startswith(
                                "http://"
                            )
                            or
                            passport_filename.startswith(
                                "https://"
                            )
                        ):

                            passport_url = passport_filename


                        # -----------------------------------------
                        # Existing static file
                        # -----------------------------------------

                        else:

                            clean_filename = os.path.basename(
                                passport_filename
                            )

                            local_passport_path = os.path.join(
                                app.root_path,
                                "static",
                                "uploads",
                                clean_filename
                            )

                            if os.path.isfile(
                                local_passport_path
                            ):

                                passport_url = url_for(
                                    "static",
                                    filename=(
                                        "uploads/"
                                        + clean_filename
                                    )
                                )


            except Exception:

                app.logger.exception(
                    "Error resolving applicant passport."
                )

                passport_url = None


            # =================================================
            # GET APPLICANT COMMUNICATIONS
            # =================================================

            cur.execute(
                """
                SELECT

                    id,

                    subject,

                    message,

                    message_type,

                    interview_date,

                    interview_time,

                    interview_location,

                    is_read,

                    created_at

                FROM applicant_messages

                WHERE application_id = %s

                ORDER BY
                    created_at DESC,
                    id DESC
                """,
                (
                    applicant_id,
                )
            )

            messages = cur.fetchall()


            # =================================================
            # COUNT UNREAD COMMUNICATIONS
            # =================================================

            cur.execute(
                """
                SELECT
                    COUNT(*) AS unread_count

                FROM applicant_messages

                WHERE application_id = %s

                AND is_read = FALSE
                """,
                (
                    applicant_id,
                )
            )

            unread_row = cur.fetchone()

            if unread_row:

                unread_count = int(
                    unread_row["unread_count"]
                    or 0
                )

            else:

                unread_count = 0


            # =================================================
            # TOTAL COMMUNICATIONS
            # =================================================

            cur.execute(
                """
                SELECT
                    COUNT(*) AS total_messages

                FROM applicant_messages

                WHERE application_id = %s
                """,
                (
                    applicant_id,
                )
            )

            total_row = cur.fetchone()

            if total_row:

                total_messages = int(
                    total_row["total_messages"]
                    or 0
                )

            else:

                total_messages = 0


            # =================================================
            # TOTAL INTERVIEW INVITATIONS
            # =================================================

            cur.execute(
                """
                SELECT
                    COUNT(*) AS interview_count

                FROM applicant_messages

                WHERE application_id = %s

                AND message_type = 'interview'
                """,
                (
                    applicant_id,
                )
            )

            interview_row = cur.fetchone()

            if interview_row:

                interview_count = int(
                    interview_row["interview_count"]
                    or 0
                )

            else:

                interview_count = 0


            # =================================================
            # UPDATE SIDEBAR UNREAD BADGE
            # =================================================

            session[
                "applicant_unread_count"
            ] = unread_count


    except Exception:

        # =====================================================
        # ROLLBACK
        # =====================================================

        try:

            conn.rollback()

        except Exception:

            pass


        # =====================================================
        # LOG ERROR
        # =====================================================

        app.logger.exception(
            "Error loading applicant portal."
        )


        # =====================================================
        # CLEAR BAD SESSION DATA
        # =====================================================

        session.pop(
            "applicant_unread_count",
            None
        )


        flash(
            "We could not load your applicant portal. "
            "Please try again.",
            "error"
        )


        return redirect(
            url_for("applicant_login")
        )


    finally:

        # =====================================================
        # CLOSE DATABASE CONNECTION
        # =====================================================

        conn.close()


    # =========================================================
    # RENDER APPLICANT PORTAL
    # =========================================================

    return render_template(
        "applicant_portal.html",

        application=application,

        worker_id=application.get("worker_id"),
        worker_id_issued_at=application.get("worker_id_issued_at"),

        # -----------------------------------------------
        # PROFESSIONAL PASSPORT URL
        # -----------------------------------------------
        passport_url=passport_url,

        messages=messages,

        unread_count=unread_count,

        total_messages=total_messages,

        interview_count=interview_count
    )
# ============================================================
# APPLICANT MESSAGES
# ============================================================
@app.route("/applicant/messages")
def applicant_messages():

    application_id = session.get(
        "application_id"
    )

    if not application_id:

        return redirect(
            url_for("applicant_login")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # GET ALL MESSAGES
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    message_type,
                    subject,
                    message,
                    interview_date,
                    interview_time,
                    interview_location,
                    is_read,
                    created_at
                FROM applicant_messages
                WHERE application_id = %s
                ORDER BY
                    created_at DESC,
                    id DESC
                """,
                (
                    application_id,
                )
            )

            messages = cur.fetchall()


            # =================================================
            # UNREAD COUNT
            # =================================================

            cur.execute(
                """
                SELECT COUNT(*) AS unread_count
                FROM applicant_messages
                WHERE application_id = %s
                AND is_read = FALSE
                """,
                (
                    application_id,
                )
            )

            unread_result = cur.fetchone()

            unread_count = (
                unread_result["unread_count"]
                if unread_result
                else 0
            )


    except Exception:

        app.logger.exception(
            "Error loading applicant messages"
        )

        messages = []
        unread_count = 0


    finally:

        conn.close()


    return render_template(
        "applicant_messages.html",
        messages=messages,
        unread_count=unread_count
    )



@app.route(
    "/applicant/messages/<int:message_id>/read",
    methods=["POST"]
)
def applicant_mark_message_read(message_id):

    application_id = session.get(
        "application_id"
    )

    if not application_id:

        return redirect(
            url_for("applicant_login")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE applicant_messages

                SET
                    is_read = TRUE

                WHERE
                    id = %s
                    AND application_id = %s
                """,
                (
                    message_id,
                    application_id
                )
            )

        conn.commit()

    except Exception:

        conn.rollback()

        app.logger.exception(
            "Error marking applicant message as read"
        )

    finally:

        conn.close()


    return redirect(
        url_for(
            "applicant_messages"
        )
    )
# ============================================================
# VIEW SINGLE APPLICANT MESSAGE
# ============================================================

@app.route("/applicant/messages/<int:message_id>")
def applicant_message(message_id):

    # --------------------------------------------------------
    # CHECK APPLICANT LOGIN
    # --------------------------------------------------------

    if not session.get("applicant_logged_in"):
        return redirect(url_for("applicant_login"))

    # --------------------------------------------------------
    # GET APPLICATION ID
    # --------------------------------------------------------

    application_id = session.get("applicant_application_id")

    # --------------------------------------------------------
    # RECOVER APPLICATION ID IF NECESSARY
    # --------------------------------------------------------

    if not application_id:

        applicant_email = (
            session.get("applicant_email")
            or session.get("email")
        )

        applicant_number = (
            session.get("applicant_number")
            or session.get("application_number")
        )

        conn = get_db()

        try:

            with conn.cursor() as cur:

                # --------------------------------------------
                # FIND BY APPLICATION NUMBER
                # --------------------------------------------

                if applicant_number:

                    cur.execute(
                        """
                        SELECT id
                        FROM applications
                        WHERE application_number = %s
                        LIMIT 1
                        """,
                        (applicant_number,)
                    )

                    row = cur.fetchone()

                    if row:
                        application_id = row["id"]

                # --------------------------------------------
                # FIND BY EMAIL
                # --------------------------------------------

                if not application_id and applicant_email:

                    cur.execute(
                        """
                        SELECT id
                        FROM applications
                        WHERE LOWER(email) = LOWER(%s)
                        ORDER BY id DESC
                        LIMIT 1
                        """,
                        (applicant_email,)
                    )

                    row = cur.fetchone()

                    if row:
                        application_id = row["id"]

        finally:

            conn.close()

    # --------------------------------------------------------
    # APPLICATION ID STILL MISSING
    # --------------------------------------------------------

    if not application_id:

        flash(
            "Your applicant session could not be verified. Please login again.",
            "error"
        )

        session.pop("applicant_application_id", None)

        return redirect(
            url_for("applicant_login")
        )

    # --------------------------------------------------------
    # SAVE APPLICATION ID
    # --------------------------------------------------------

    session["applicant_application_id"] = application_id

    # --------------------------------------------------------
    # GET THE MESSAGE
    # --------------------------------------------------------

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    application_id,
                    subject,
                    message,
                    message_type,
                    is_read,
                    created_at
                FROM applicant_messages
                WHERE id = %s
                  AND application_id = %s
                LIMIT 1
                """,
                (
                    message_id,
                    application_id
                )
            )

            message = cur.fetchone()

            # ------------------------------------------------
            # MESSAGE DOES NOT EXIST
            # ------------------------------------------------

            if not message:

                flash(
                    "Message not found.",
                    "error"
                )

                return redirect(
                    url_for("applicant_messages")
                )

            # ------------------------------------------------
            # MARK MESSAGE AS READ
            # ------------------------------------------------

            cur.execute(
                """
                UPDATE applicant_messages
                SET is_read = TRUE
                WHERE id = %s
                  AND application_id = %s
                """,
                (
                    message_id,
                    application_id
                )
            )

        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()

    # --------------------------------------------------------
    # GET UPDATED UNREAD COUNT
    # --------------------------------------------------------

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT COUNT(*) AS unread_count
                FROM applicant_messages
                WHERE application_id = %s
                  AND is_read = FALSE
                """,
                (application_id,)
            )

            row = cur.fetchone()

            unread_count = int(
                row["unread_count"]
            ) if row else 0

    finally:

        conn.close()

    # --------------------------------------------------------
    # UPDATE SESSION BADGE
    # --------------------------------------------------------

    session["applicant_unread_count"] = unread_count

    # --------------------------------------------------------
    # RENDER MESSAGE
    # --------------------------------------------------------

    return render_template(
        "applicant_message.html",
        message=message,
        unread_count=unread_count
    )

# ============================================================
# ADMIN SETTINGS
# ============================================================
@app.route(
    "/admin/settings",
    methods=["GET", "POST"]
)
def admin_settings():

    # =========================================================
    # ADMIN AUTHENTICATION
    # =========================================================

    if not admin_required():

        return redirect(
            url_for("admin_login")
        )


    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # GET EXISTING SETTINGS
            # =================================================

            cur.execute(
                """
                SELECT *
                FROM company_settings
                ORDER BY id ASC
                LIMIT 1
                """
            )

            existing_settings = cur.fetchone()


            # =================================================
            # POST
            # =================================================

            if request.method == "POST":

                # =================================================
                # COMPANY INFORMATION
                # =================================================

                company_name = (
                    request.form.get(
                        "company_name",
                        ""
                    ).strip()
                )

                company_email = (
                    request.form.get(
                        "company_email",
                        ""
                    ).strip()
                )

                company_phone = (
                    request.form.get(
                        "company_phone",
                        ""
                    ).strip()
                )

                company_address = (
                    request.form.get(
                        "company_address",
                        ""
                    ).strip()
                )

                company_website = (
                    request.form.get(
                        "company_website",
                        ""
                    ).strip()
                )

                footer_text = (
                    request.form.get(
                        "footer_text",
                        ""
                    ).strip()
                )


                # =================================================
                # APPLICATION SETTINGS
                # =================================================

                application_status = (
                    request.form.get(
                        "application_status",
                        "Open"
                    ).strip()
                )


                if application_status not in (
                    "Open",
                    "Closed"
                ):

                    application_status = "Open"


                application_deadline = (
                    request.form.get(
                        "application_deadline",
                        ""
                    ).strip()
                )


                if not application_deadline:

                    application_deadline = None


                # =================================================
                # ATTENDANCE ENABLED
                # =================================================

                attendance_enabled = (
                    request.form.get(
                        "attendance_enabled"
                    ) == "1"
                )


                # =================================================
                # COMPANY GPS LOCATION
                # =================================================

                latitude_raw = (
                    request.form.get(
                        "company_latitude",
                        ""
                    ).strip()
                )

                longitude_raw = (
                    request.form.get(
                        "company_longitude",
                        ""
                    ).strip()
                )


                try:

                    company_latitude = (
                        float(latitude_raw)
                        if latitude_raw
                        else None
                    )

                    company_longitude = (
                        float(longitude_raw)
                        if longitude_raw
                        else None
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    flash(
                        "Please enter valid company GPS coordinates.",
                        "error"
                    )

                    return redirect(
                        url_for("admin_settings")
                    )


                # =================================================
                # VALIDATE LATITUDE
                # =================================================

                if company_latitude is not None:

                    if not (
                        -90
                        <= company_latitude
                        <= 90
                    ):

                        flash(
                            "Company latitude must be between -90 and 90.",
                            "error"
                        )

                        return redirect(
                            url_for("admin_settings")
                        )


                # =================================================
                # VALIDATE LONGITUDE
                # =================================================

                if company_longitude is not None:

                    if not (
                        -180
                        <= company_longitude
                        <= 180
                    ):

                        flash(
                            "Company longitude must be between -180 and 180.",
                            "error"
                        )

                        return redirect(
                            url_for("admin_settings")
                        )


                # =================================================
                # ATTENDANCE RADIUS
                # =================================================

                attendance_radius_raw = (
                    request.form.get(
                        "attendance_radius",
                        "100"
                    ).strip()
                )


                try:

                    attendance_radius = int(
                        attendance_radius_raw
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    attendance_radius = 100


                if attendance_radius < 20:

                    attendance_radius = 20


                if attendance_radius > 5000:

                    attendance_radius = 5000


                # =================================================
                # WORKING HOURS
                # =================================================

                clock_in_start = (
                    request.form.get(
                        "clock_in_start",
                        "06:00"
                    ).strip()
                )

                clock_in_end = (
                    request.form.get(
                        "clock_in_end",
                        "10:00"
                    ).strip()
                )

                clock_out_start = (
                    request.form.get(
                        "clock_out_start",
                        "15:00"
                    ).strip()
                )

                clock_out_end = (
                    request.form.get(
                        "clock_out_end",
                        "23:00"
                    ).strip()
                )


                # =================================================
                # VALIDATE WORKING HOURS
                # =================================================

                try:

                    datetime.strptime(
                        clock_in_start,
                        "%H:%M"
                    )

                    datetime.strptime(
                        clock_in_end,
                        "%H:%M"
                    )

                    datetime.strptime(
                        clock_out_start,
                        "%H:%M"
                    )

                    datetime.strptime(
                        clock_out_end,
                        "%H:%M"
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    flash(
                        "Please provide valid attendance times.",
                        "error"
                    )

                    return redirect(
                        url_for("admin_settings")
                    )


                # =================================================
                # LATE THRESHOLD
                # =================================================

                late_after_raw = (
                    request.form.get(
                        "late_after_minutes",
                        "15"
                    ).strip()
                )


                try:

                    late_after_minutes = int(
                        late_after_raw
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    late_after_minutes = 15


                if late_after_minutes < 0:

                    late_after_minutes = 0


                # =================================================
                # EARLY CLOCK-OUT THRESHOLD
                # =================================================

                early_before_raw = (
                    request.form.get(
                        "early_before_minutes",
                        "15"
                    ).strip()
                )


                try:

                    early_before_minutes = int(
                        early_before_raw
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    early_before_minutes = 15


                if early_before_minutes < 0:

                    early_before_minutes = 0


                # =================================================
                # ADMIN ACCOUNT
                # =================================================

                admin_username = (
                    request.form.get(
                        "admin_username",
                        ""
                    ).strip()
                )

                admin_password = (
                    request.form.get(
                        "admin_password",
                        ""
                    ).strip()
                )

                confirm_admin_password = (
                    request.form.get(
                        "confirm_admin_password",
                        ""
                    ).strip()
                )


                # =================================================
                # ADMIN USERNAME VALIDATION
                # =================================================

                if not admin_username:

                    flash(
                        "Admin username cannot be empty.",
                        "error"
                    )

                    return redirect(
                        url_for("admin_settings")
                    )

                # =================================================
                # CHECK ADMIN USERNAME DUPLICATE
                # =================================================
                
                admin_id = session.get("admin_id")
                
                if not admin_id:
                    flash("Administrator session expired. Please log in again.", "error")
                    return redirect(url_for("admin_login"))
                
                cur.execute(
                    """
                    SELECT id
                    FROM admin_users
                    WHERE LOWER(username) = LOWER(%s)
                      AND id <> %s
                    LIMIT 1
                    """,
                    (admin_username, admin_id)
                )
                
                duplicate_admin = cur.fetchone()
                
                if duplicate_admin:
                    flash(
                        "This administrator username is already in use.",
                        "error"
                    )
                    return redirect(url_for("admin_settings"))

                # =================================================
                # ADMIN PASSWORD
                # =================================================

                admin_password_hash = None


                if admin_password:

                    if len(admin_password) < 6:

                        flash(
                            "Admin password must contain at least 6 characters.",
                            "error"
                        )

                        return redirect(
                            url_for("admin_settings")
                        )


                    if (
                        admin_password
                        != confirm_admin_password
                    ):

                        flash(
                            "Admin passwords do not match.",
                            "error"
                        )

                        return redirect(
                            url_for("admin_settings")
                        )


                    admin_password_hash = (
                        generate_password_hash(
                            admin_password
                        )
                    )


                # =================================================
                # CLOUDINARY LOGO
                # =================================================

                logo_url = None

                logo_file = request.files.get(
                    "logo"
                )


                if (
                    logo_file
                    and logo_file.filename
                ):

                    # -------------------------------------------------
                    # Validate extension
                    # -------------------------------------------------

                    original_filename = secure_filename(
                        logo_file.filename
                    )


                    if "." not in original_filename:

                        flash(
                            "Invalid logo file.",
                            "error"
                        )

                        return redirect(
                            url_for("admin_settings")
                        )


                    extension = (
                        original_filename
                        .rsplit(".", 1)[1]
                        .lower()
                    )


                    allowed_extensions = {
                        "png",
                        "jpg",
                        "jpeg",
                        "webp"
                    }


                    if extension not in allowed_extensions:

                        flash(
                            "Invalid logo format. "
                            "Please upload PNG, JPG, JPEG or WEBP.",
                            "error"
                        )

                        return redirect(
                            url_for("admin_settings")
                        )


                    # -------------------------------------------------
                    # Check Cloudinary configuration
                    # -------------------------------------------------

                    cloud_name = os.environ.get(
                        "CLOUDINARY_CLOUD_NAME"
                    )

                    api_key = os.environ.get(
                        "CLOUDINARY_API_KEY"
                    )

                    api_secret = os.environ.get(
                        "CLOUDINARY_API_SECRET"
                    )


                    if not all([
                        cloud_name,
                        api_key,
                        api_secret
                    ]):

                        app.logger.error(
                            "Cloudinary environment variables are missing."
                        )

                        flash(
                            "Cloudinary is not configured correctly. "
                            "Please check the Render environment variables.",
                            "error"
                        )

                        return redirect(
                            url_for("admin_settings")
                        )


                    # -------------------------------------------------
                    # Upload to Cloudinary
                    # -------------------------------------------------

                    try:

                        upload_result = (
                            cloudinary.uploader.upload(
                                logo_file,
                                folder="avking/company",
                                public_id="company_logo",
                                overwrite=True,
                                resource_type="image",
                                transformation=[
                                    {
                                        "width": 1000,
                                        "height": 1000,
                                        "crop": "limit",
                                        "quality": "auto"
                                    }
                                ]
                            )
                        )


                        logo_url = (
                            upload_result.get(
                                "secure_url"
                            )
                        )


                        if not logo_url:

                            raise RuntimeError(
                                "Cloudinary did not return a secure URL."
                            )


                        app.logger.info(
                            "Company logo uploaded successfully to Cloudinary."
                        )


                    except Exception:

                        app.logger.exception(
                            "Cloudinary logo upload failed."
                        )

                        flash(
                            "Unable to upload company logo. "
                            "Please try again.",
                            "error"
                        )

                        return redirect(
                            url_for("admin_settings")
                        )

                # =================================================
                # CLOUDINARY AUTHORISED SIGNATURE UPLOAD
                # =================================================

                signature_url = None

                signature_file = request.files.get("signature")

                if signature_file and signature_file.filename:

                    signature_filename = secure_filename(
                        signature_file.filename
                    )

                    allowed_signature_extensions = {
                        "png", "jpg", "jpeg", "webp"
                    }

                    if (
                        "." not in signature_filename
                        or signature_filename.rsplit(".", 1)[1].lower()
                        not in allowed_signature_extensions
                    ):
                        flash(
                            "Invalid signature format. Upload PNG, JPG, JPEG or WEBP.",
                            "error"
                        )
                        return redirect(url_for("admin_settings"))

                    try:
                        signature_upload = cloudinary.uploader.upload(
                            signature_file,
                            folder="avking/company",
                            public_id="authorised_signature",
                            overwrite=True,
                            resource_type="image",
                            transformation=[
                                {
                                    "quality": "auto",
                                    "fetch_format": "auto"
                                }
                            ]
                        )

                        signature_url = signature_upload.get("secure_url")

                        if not signature_url:
                            raise RuntimeError(
                                "Cloudinary did not return a signature URL."
                            )

                    except Exception:
                        app.logger.exception(
                            "Authorised signature upload failed."
                        )
                        flash(
                            "Unable to upload authorised signature. Please try again.",
                            "error"
                        )
                        return redirect(url_for("admin_settings"))


                # =================================================
                # CREATE SETTINGS
                # =================================================

                if not existing_settings:

                    cur.execute(
                        """
                        INSERT INTO company_settings
                        (
                            company_name,
                            company_email,
                            company_phone,
                            company_address,
                            company_website,
                            footer_text,

                            application_status,
                            application_deadline,

                            logo,

                            admin_username,
                            admin_password_hash,

                            attendance_enabled,

                            company_latitude,
                            company_longitude,

                            attendance_radius,

                            clock_in_start,
                            clock_in_end,

                            clock_out_start,
                            clock_out_end,

                            late_after_minutes,
                            early_before_minutes
                        )

                        VALUES
                        (
                            %s,
                            %s,
                            %s,
                            %s,
                            %s,
                            %s,

                            %s,
                            %s,

                            %s,

                            %s,
                            %s,

                            %s,

                            %s,
                            %s,

                            %s,

                            %s,
                            %s,

                            %s,
                            %s,

                            %s,
                            %s
                        )
                        """,
                        (
                            company_name,
                            company_email,
                            company_phone,
                            company_address,
                            company_website,
                            footer_text,

                            application_status,
                            application_deadline,

                            logo_url,

                            admin_username,
                            admin_password_hash,

                            attendance_enabled,

                            company_latitude,
                            company_longitude,

                            attendance_radius,

                            clock_in_start,
                            clock_in_end,

                            clock_out_start,
                            clock_out_end,

                            late_after_minutes,
                            early_before_minutes
                        )
                    )


                # =================================================
                # UPDATE EXISTING SETTINGS
                # =================================================

                else:

                    settings_id = (
                        existing_settings["id"]
                    )


                    # =================================================
                    # UPDATE WITH NEW LOGO
                    # =================================================

                    if logo_url:

                        cur.execute(
                            """
                            UPDATE company_settings

                            SET

                                company_name = %s,
                                company_email = %s,
                                company_phone = %s,
                                company_address = %s,
                                company_website = %s,
                                footer_text = %s,

                                application_status = %s,
                                application_deadline = %s,

                                logo = %s,

                                admin_username = %s,

                                attendance_enabled = %s,

                                company_latitude = %s,
                                company_longitude = %s,

                                attendance_radius = %s,

                                clock_in_start = %s,
                                clock_in_end = %s,

                                clock_out_start = %s,
                                clock_out_end = %s,

                                late_after_minutes = %s,
                                early_before_minutes = %s

                            WHERE id = %s
                            """,
                            (
                                company_name,
                                company_email,
                                company_phone,
                                company_address,
                                company_website,
                                footer_text,

                                application_status,
                                application_deadline,

                                logo_url,

                                admin_username,

                                attendance_enabled,

                                company_latitude,
                                company_longitude,

                                attendance_radius,

                                clock_in_start,
                                clock_in_end,

                                clock_out_start,
                                clock_out_end,

                                late_after_minutes,
                                early_before_minutes,

                                settings_id
                            )
                        )


                    # =================================================
                    # UPDATE WITHOUT CHANGING LOGO
                    # =================================================

                    else:

                        cur.execute(
                            """
                            UPDATE company_settings

                            SET

                                company_name = %s,
                                company_email = %s,
                                company_phone = %s,
                                company_address = %s,
                                company_website = %s,
                                footer_text = %s,

                                application_status = %s,
                                application_deadline = %s,

                                admin_username = %s,

                                attendance_enabled = %s,

                                company_latitude = %s,
                                company_longitude = %s,

                                attendance_radius = %s,

                                clock_in_start = %s,
                                clock_in_end = %s,

                                clock_out_start = %s,
                                clock_out_end = %s,

                                late_after_minutes = %s,
                                early_before_minutes = %s

                            WHERE id = %s
                            """,
                            (
                                company_name,
                                company_email,
                                company_phone,
                                company_address,
                                company_website,
                                footer_text,

                                application_status,
                                application_deadline,

                                admin_username,

                                attendance_enabled,

                                company_latitude,
                                company_longitude,

                                attendance_radius,

                                clock_in_start,
                                clock_in_end,

                                clock_out_start,
                                clock_out_end,

                                late_after_minutes,
                                early_before_minutes,

                                settings_id
                            )
                        )


                    # =================================================
                    # UPDATE ADMIN PASSWORD
                    # =================================================

                    if admin_password_hash:

                        cur.execute(
                            """
                            UPDATE company_settings

                            SET
                                admin_password_hash = %s

                            WHERE id = %s
                            """,
                            (
                                admin_password_hash,
                                settings_id
                            )
                        )
                # =================================================
                # UPDATE ACTUAL ADMIN LOGIN ACCOUNT
                # =================================================
                
                if admin_password_hash:
                
                    cur.execute(
                        """
                        UPDATE admin_users
                        SET
                            username = %s,
                            password_hash = %s
                        WHERE id = %s
                        """,
                        (
                            admin_username,
                            admin_password_hash,
                            admin_id
                        )
                    )
                
                else:
                
                    cur.execute(
                        """
                        UPDATE admin_users
                        SET username = %s
                        WHERE id = %s
                        """,
                        (
                            admin_username,
                            admin_id
                        )
                    )
                
                if cur.rowcount != 1:
                    raise RuntimeError(
                        "Administrator account could not be updated."
                    )

                # =================================================
                # SAVE AUTHORISED SIGNATURE URL
                # =================================================

                if signature_url:

                    cur.execute(
                        """
                        UPDATE company_settings
                        SET signature_url = %s
                        WHERE id = (
                            SELECT id
                            FROM company_settings
                            ORDER BY id DESC
                            LIMIT 1
                        )
                        """,
                        (signature_url,)
                    )

                # =================================================
                # COMMIT
                # =================================================

                conn.commit()

                # UPDATE CURRENT ADMIN SESSION
                
                session["admin_username"] = admin_username
                # =================================================
                # SUCCESS
                # =================================================

                flash(
                    "Settings updated successfully.",
                    "success"
                )


                return redirect(
                    url_for(
                        "admin_settings"
                    )
                )


            # =================================================
            # GET CURRENT SETTINGS
            # =================================================

            cur.execute(
                """
                SELECT *
                FROM company_settings
                ORDER BY id ASC
                LIMIT 1
                """
            )

            settings = cur.fetchone()


    except Exception:

        try:
            conn.rollback()
        except Exception:
            pass

        app.logger.exception(
            "Error updating company settings"
        )

        flash(
            "Unable to update company settings. "
            "Please try again.",
            "error"
        )

        settings = None


    finally:

        conn.close()


    # =========================================================
    # RENDER SETTINGS
    # =========================================================

    return render_template(
        "admin_settings.html",
        settings=settings
    )
# ============================================================
# ADMIN APPLICATION DOCUMENT ROUTES
# CLOUDINARY
# ============================================================
@app.route("/admin/download-file/<path:filename>")
def admin_download_file(filename):

    # =========================================================
    # ADMIN AUTHENTICATION
    # =========================================================

    if not admin_required():
        return redirect(url_for("admin_login"))

    # =========================================================
    # BASIC VALIDATION
    # =========================================================

    requested_filename = str(filename or "").strip()

    if not requested_filename:
        flash(
            "Invalid document requested.",
            "error"
        )

        return redirect(
            url_for("admin_applications")
        )

    # =========================================================
    # DATABASE LOOKUP
    # =========================================================

    applicant = None

    try:

        conn = get_db()

        try:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT
                        id,
                        application_number,
                        first_name,
                        middle_name,
                        last_name,
                        passport_filename,
                        cv_filename,
                        qualification_filename
                    FROM applications
                    WHERE
                        passport_filename = %s
                        OR cv_filename = %s
                        OR qualification_filename = %s
                        OR passport_filename LIKE %s
                        OR cv_filename LIKE %s
                        OR qualification_filename LIKE %s
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (
                        requested_filename,
                        requested_filename,
                        requested_filename,

                        "%" + requested_filename + "%",
                        "%" + requested_filename + "%",
                        "%" + requested_filename + "%"
                    )
                )

                applicant = cur.fetchone()

        finally:

            conn.close()

    except Exception:

        app.logger.exception(
            "Error locating applicant document: %s",
            requested_filename
        )

        flash(
            "Unable to locate the requested document.",
            "error"
        )

        return redirect(
            url_for("admin_applications")
        )

    # =========================================================
    # APPLICATION NOT FOUND
    # =========================================================

    if not applicant:

        app.logger.warning(
            "No application found for document: %s",
            requested_filename
        )

        flash(
            "The requested document could not be found.",
            "error"
        )

        return redirect(
            url_for("admin_applications")
        )

    # =========================================================
    # DETERMINE REQUESTED DOCUMENT
    # =========================================================

    possible_documents = [

        (
            "Passport Photograph",
            applicant["passport_filename"]
        ),

        (
            "Curriculum Vitae",
            applicant["cv_filename"]
        ),

        (
            "Qualification / Result",
            applicant["qualification_filename"]
        )
    ]

    stored_document = None
    document_type = None

    # =========================================================
    # EXACT MATCH
    # =========================================================

    for doc_type, value in possible_documents:

        if not value:
            continue

        value = str(value).strip()

        if value == requested_filename:

            stored_document = value
            document_type = doc_type

            break

    # =========================================================
    # CLOUDINARY URL / FILENAME MATCH
    # =========================================================

    if not stored_document:

        requested_clean = (
            requested_filename
            .strip()
            .lower()
        )

        for doc_type, value in possible_documents:

            if not value:
                continue

            value = str(value).strip()

            value_without_query = value.split(
                "?",
                1
            )[0]

            basename = os.path.basename(
                value_without_query
            )

            basename = unquote(
                basename
            )

            if (
                basename.lower() == requested_clean
                or
                requested_clean in value_without_query.lower()
            ):

                stored_document = value
                document_type = doc_type

                break

    # =========================================================
    # DOCUMENT NOT FOUND
    # =========================================================

    if not stored_document:

        app.logger.warning(
            "Document matched application but could not "
            "be determined. Application=%s Requested=%s",
            applicant["id"],
            requested_filename
        )

        flash(
            "The requested document is unavailable.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=applicant["id"]
            )
        )

    # =========================================================
    # VALIDATE CLOUDINARY URL
    # =========================================================

    cloudinary_url = stored_document.strip()

    if not (
        cloudinary_url.startswith("https://")
        or
        cloudinary_url.startswith("http://")
    ):

        app.logger.warning(
            "Applicant document is not a valid remote URL. "
            "Application=%s Document=%s",
            applicant["id"],
            cloudinary_url
        )

        flash(
            "This document does not contain a valid Cloudinary URL.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=applicant["id"]
            )
        )

    # =========================================================
    # SECURITY: VALIDATE CLOUDINARY HOST
    # =========================================================

    try:

        parsed_url = urlparse(
            cloudinary_url
        )

        hostname = (
            parsed_url.hostname
            or ""
        ).lower()

    except Exception:

        hostname = ""

    valid_cloudinary_host = (
        hostname == "cloudinary.com"
        or
        hostname.endswith(".cloudinary.com")
    )

    if not valid_cloudinary_host:

        app.logger.warning(
            "Blocked non-Cloudinary document URL. "
            "Application=%s Host=%s URL=%s",
            applicant["id"],
            hostname,
            cloudinary_url
        )

        flash(
            "The document storage URL is invalid.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=applicant["id"]
            )
        )

    # =========================================================
    # LOG ACCESS
    # =========================================================

    applicant_name = " ".join(
        part
        for part in [
            applicant.get("first_name"),
            applicant.get("middle_name"),
            applicant.get("last_name")
        ]
        if part
    )

    app.logger.info(
        "ADMIN DOCUMENT DOWNLOAD | "
        "Application=%s | Applicant=%s | Type=%s",
        applicant["application_number"],
        applicant_name,
        document_type
    )

    # =========================================================
    # DOWNLOAD FROM CLOUDINARY
    # =========================================================

    try:

        response = requests.get(
            cloudinary_url,
            timeout=30,
            allow_redirects=True
        )

        response.raise_for_status()

    except requests.RequestException:

        app.logger.exception(
            "Cloudinary download failed. "
            "Application=%s URL=%s",
            applicant["id"],
            cloudinary_url
        )

        flash(
            "Unable to download this document from Cloudinary.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=applicant["id"]
            )
        )

    # =========================================================
    # CHECK THAT FILE WAS ACTUALLY RETURNED
    # =========================================================

    file_content = response.content

    if not file_content:

        app.logger.warning(
            "Cloudinary returned an empty document. "
            "Application=%s",
            applicant["id"]
        )

        flash(
            "The requested document is empty or unavailable.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=applicant["id"]
            )
        )

    # =========================================================
    # DETERMINE FILE EXTENSION
    # =========================================================

    url_path = parsed_url.path

    original_name = os.path.basename(
        url_path
    )

    original_name = unquote(
        original_name
    )

    # Remove Cloudinary transformation-related oddities
    original_name = original_name.split(
        "?",
        1
    )[0]

    # =========================================================
    # FALLBACK FILENAMES
    # =========================================================

    if document_type == "Passport Photograph":

        default_filename = (
            f"passport_"
            f"{applicant['application_number']}"
        )

    elif document_type == "Curriculum Vitae":

        default_filename = (
            f"CV_"
            f"{applicant['application_number']}"
        )

    else:

        default_filename = (
            f"Qualification_"
            f"{applicant['application_number']}"
        )

    # =========================================================
    # DETERMINE MIME TYPE
    # =========================================================

    content_type = (
        response.headers.get(
            "Content-Type",
            ""
        ).split(
            ";",
            1
        )[0].strip().lower()
    )

    if not content_type:

        guessed_type, _ = mimetypes.guess_type(
            original_name
        )

        content_type = (
            guessed_type
            or
            "application/octet-stream"
        )

    # =========================================================
    # DETERMINE EXTENSION
    # =========================================================

    extension = os.path.splitext(
        original_name
    )[1]

    if not extension:

        extension_map = {

            "application/pdf": ".pdf",

            "image/jpeg": ".jpg",
            "image/jpg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",

            "application/msword": ".doc",

            "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                ".docx"
        }

        extension = extension_map.get(
            content_type,
            ""
        )

    # =========================================================
    # FINAL DOWNLOAD FILENAME
    # =========================================================

    download_filename = (
        default_filename
        + extension
    )

    # =========================================================
    # RETURN REAL DOWNLOAD
    # =========================================================

    return send_file(
        io.BytesIO(file_content),
        mimetype=content_type,
        as_attachment=True,
        download_name=download_filename,
        max_age=0
    )

# ============================================================
# ADMIN APPLICATION DOCUMENT VIEW / DOWNLOAD
# CLOUDINARY + POSTGRESQL + RENDER
# ============================================================

import os
import io
import requests

from flask import (
    redirect,
    url_for,
    flash,
    send_file,
    abort
)


# ============================================================
# GET APPLICANT DOCUMENT URL
# ============================================================

def get_application_document_url(application_id, document_type):

    allowed_documents = {
        "cv": "cv_filename",
        "passport": "passport_filename",
        "result": "qualification_filename",
    }

    column = allowed_documents.get(
        str(document_type).strip().lower()
    )

    if not column:
        return None

    conn = None

    try:

        conn = get_db()

        with conn.cursor() as cur:

            cur.execute(
                f"""
                SELECT {column}
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (application_id,)
            )

            row = cur.fetchone()

            if not row:
                return None

            value = row[column]

            if not value:
                return None

            value = str(value).strip()

            if not value:
                return None

            return value

    except Exception:

        app.logger.exception(
            "Error retrieving %s document for application %s",
            document_type,
            application_id
        )

        return None

    finally:

        if conn:

            try:
                conn.close()
            except Exception:
                pass


# ============================================================
# VIEW APPLICATION DOCUMENT
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/document/<document_type>/view",
    methods=["GET"]
)
def admin_view_application_document(
    application_id,
    document_type
):

    # --------------------------------------------------------
    # ADMIN LOGIN
    # --------------------------------------------------------

    if not admin_required():

        return redirect(
            url_for("admin_login")
        )

    document_type = str(
        document_type
    ).strip().lower()

    if document_type not in {
        "cv",
        "passport",
        "result"
    }:

        flash(
            "Invalid document requested.",
            "error"
        )

        return redirect(
            url_for(
                "admin_applications"
            )
        )

    # --------------------------------------------------------
    # GET CLOUDINARY URL
    # --------------------------------------------------------

    document_url = get_application_document_url(
        application_id,
        document_type
    )

    if not document_url:

        flash(
            "This document is not available.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )

    # --------------------------------------------------------
    # CLOUDINARY URL
    # --------------------------------------------------------

    if document_url.startswith(
        (
            "https://",
            "http://"
        )
    ):

        app.logger.info(
            "Viewing %s for application %s",
            document_type,
            application_id
        )

        return redirect(
            document_url
        )

    # --------------------------------------------------------
    # INVALID URL
    # --------------------------------------------------------

    flash(
        "The stored document URL is invalid.",
        "error"
    )

    return redirect(
        url_for(
            "admin_application_details",
            application_id=application_id
        )
    )


# ============================================================
# DOWNLOAD APPLICATION DOCUMENT
# ============================================================

@app.route(
    "/admin/applications/<int:application_id>/document/<document_type>/download",
    methods=["GET"]
)
def admin_download_application_document(
    application_id,
    document_type
):

    # --------------------------------------------------------
    # ADMIN LOGIN
    # --------------------------------------------------------

    if not admin_required():

        return redirect(
            url_for("admin_login")
        )

    document_type = str(
        document_type
    ).strip().lower()

    if document_type not in {
        "cv",
        "passport",
        "result"
    }:

        flash(
            "Invalid document requested.",
            "error"
        )

        return redirect(
            url_for(
                "admin_applications"
            )
        )

    # --------------------------------------------------------
    # GET CLOUDINARY URL
    # --------------------------------------------------------

    document_url = get_application_document_url(
        application_id,
        document_type
    )

    if not document_url:

        flash(
            "This document is not available.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )

    # --------------------------------------------------------
    # MAKE SURE IT IS A CLOUDINARY URL
    # --------------------------------------------------------

    if not document_url.startswith(
        (
            "https://",
            "http://"
        )
    ):

        flash(
            "The stored document URL is invalid.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )

    # --------------------------------------------------------
    # DOWNLOAD FROM CLOUDINARY
    #
    # We download the file through the Flask server and send
    # it to the administrator as an attachment.
    #
    # This avoids depending on Render's temporary filesystem.
    # --------------------------------------------------------

    try:

        response = requests.get(
            document_url,
            timeout=30,
            allow_redirects=True
        )

        response.raise_for_status()

    except requests.RequestException:

        app.logger.exception(
            "Unable to download %s document for application %s",
            document_type,
            application_id
        )

        flash(
            "Unable to download the document from Cloudinary.",
            "error"
        )

        return redirect(
            url_for(
                "admin_application_details",
                application_id=application_id
            )
        )

    # --------------------------------------------------------
    # DETERMINE FILE NAME
    # --------------------------------------------------------

    extension = ""

    content_type = (
        response.headers.get(
            "Content-Type",
            ""
        )
        .split(";")[0]
        .lower()
    )

    extension_map = {

        "application/pdf": ".pdf",

        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",

        "application/msword": ".doc",

        "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            ".docx",

        "application/vnd.ms-excel": ".xls",

        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
            ".xlsx",
    }

    extension = extension_map.get(
        content_type,
        ""
    )

    # --------------------------------------------------------
    # FRIENDLY DOWNLOAD NAME
    # --------------------------------------------------------

    document_names = {

        "cv": "Applicant_CV",

        "passport": "Applicant_Passport",

        "result": "Applicant_Result",
    }

    download_name = (
        document_names.get(
            document_type,
            "Applicant_Document"
        )
        + extension
    )

    # --------------------------------------------------------
    # SEND FILE
    # --------------------------------------------------------

    return send_file(

        io.BytesIO(
            response.content
        ),

        mimetype=(
            content_type
            or "application/octet-stream"
        ),

        as_attachment=True,

        download_name=download_name
    )

@app.route("/admin/reports/export/pdf")
def export_admin_reports_pdf():

    # =========================================================
    # CHECK ADMIN LOGIN
    # =========================================================

    if not admin_required():
        return redirect(url_for("admin_login"))

    # =========================================================
    # IMPORT PDF COMPONENTS
    # =========================================================

    from io import BytesIO
    from datetime import datetime

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle
    )
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        Image
    )

    # =========================================================
    # DATABASE
    # =========================================================

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =====================================================
            # COMPANY SETTINGS
            # =====================================================

            cur.execute(
                """
                SELECT
                    company_name,
                    company_email,
                    company_phone,
                    company_address,
                    company_website,
                    footer_text,
                    logo
                FROM company_settings
                ORDER BY id ASC
                LIMIT 1
                """
            )

            settings = cur.fetchone()

            # =====================================================
            # APPLICATION REPORT
            #
            # created_at REMOVED
            # because it does not exist in PostgreSQL table
            # =====================================================

            cur.execute(
                """
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    gender,
                    phone,
                    email,
                    state,
                    lga,
                    position_applied,
                    highest_qualification,
                    status
                FROM applications
                ORDER BY id DESC
                """
            )

            applications = cur.fetchall()

    finally:

        conn.close()

    # =========================================================
    # COMPANY INFORMATION
    # =========================================================

    if settings:

        company_name = (
            settings["company_name"]
            or "AV KING VET DRUG VENTURE"
        )

        company_email = (
            settings["company_email"]
            or ""
        )

        company_phone = (
            settings["company_phone"]
            or ""
        )

        company_address = (
            settings["company_address"]
            or ""
        )

        company_website = (
            settings["company_website"]
            or ""
        )

        footer_text = (
            settings["footer_text"]
            or ""
        )

        logo_filename = (
            settings["logo"]
            or ""
        )

    else:

        company_name = "AV KING VET DRUG VENTURE"
        company_email = ""
        company_phone = ""
        company_address = ""
        company_website = ""
        footer_text = ""
        logo_filename = ""

    # =========================================================
    # PDF BUFFER
    # =========================================================

    buffer = BytesIO()

    # =========================================================
    # PDF DOCUMENT
    # =========================================================

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=10 * mm,
        leftMargin=10 * mm,
        topMargin=10 * mm,
        bottomMargin=14 * mm
    )

    # =========================================================
    # STYLES
    # =========================================================

    styles = getSampleStyleSheet()

    company_name_style = ParagraphStyle(
        "CompanyName",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#111827"),
        spaceAfter=4
    )

    company_info_style = ParagraphStyle(
        "CompanyInfo",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#4b5563")
    )

    report_title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#111827"),
        spaceBefore=7,
        spaceAfter=4
    )

    date_style = ParagraphStyle(
        "DateStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#6b7280"),
        spaceAfter=10
    )

    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=6.4,
        leading=8,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#374151")
    )

    center_body_style = ParagraphStyle(
        "CenterBodyStyle",
        parent=body_style,
        alignment=TA_CENTER
    )

    header_style = ParagraphStyle(
        "HeaderStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=6.5,
        leading=8,
        alignment=TA_CENTER,
        textColor=colors.white
    )

    # =========================================================
    # STORY
    # =========================================================

    story = []

    # =========================================================
    # COMPANY LOGO
    # =========================================================

    if logo_filename:

        logo_path = os.path.join(
            app.root_path,
            "static",
            "uploads",
            logo_filename
        )

        if os.path.exists(logo_path):

            try:

                logo = Image(
                    logo_path,
                    width=23 * mm,
                    height=23 * mm,
                    kind="proportional"
                )

                logo.hAlign = "CENTER"

                story.append(logo)

                story.append(
                    Spacer(1, 3 * mm)
                )

            except Exception:

                app.logger.warning(
                    "Unable to load company logo for PDF.",
                    exc_info=True
                )

    # =========================================================
    # COMPANY NAME
    # =========================================================

    story.append(
        Paragraph(
            company_name,
            company_name_style
        )
    )

    # =========================================================
    # ADDRESS
    # =========================================================

    if company_address:

        story.append(
            Paragraph(
                company_address,
                company_info_style
            )
        )

    # =========================================================
    # CONTACT INFORMATION
    # =========================================================

    contact_parts = []

    if company_phone:

        contact_parts.append(
            f"Phone: {company_phone}"
        )

    if company_email:

        contact_parts.append(
            f"Email: {company_email}"
        )

    if contact_parts:

        story.append(
            Paragraph(
                " &nbsp;&nbsp; | &nbsp;&nbsp; ".join(
                    contact_parts
                ),
                company_info_style
            )
        )

    # =========================================================
    # WEBSITE
    # =========================================================

    if company_website:

        story.append(
            Paragraph(
                company_website,
                company_info_style
            )
        )

    story.append(
        Spacer(1, 4 * mm)
    )

    # =========================================================
    # DIVIDER
    # =========================================================

    divider = Table(
        [[""]],
        colWidths=[277 * mm],
        rowHeights=[1]
    )

    divider.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor("#d1d5db")
                )
            ]
        )
    )

    story.append(divider)

    # =========================================================
    # REPORT TITLE
    # =========================================================

    story.append(
        Paragraph(
            "APPLICANT RECRUITMENT REPORT",
            report_title_style
        )
    )

    # =========================================================
    # REPORT DATE
    # =========================================================

    generated_date = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )

    story.append(
        Paragraph(
            f"Generated on {generated_date}",
            date_style
        )
    )

    # =========================================================
    # CALCULATE SUMMARY
    # =========================================================

    total_applications = len(
        applications
    )

    pending_count = 0
    review_count = 0
    shortlisted_count = 0
    approved_count = 0
    rejected_count = 0

    for application in applications:

        status = (
            application["status"]
            or "Pending"
        )

        status = str(status).strip().lower()

        if status == "pending":

            pending_count += 1

        elif status == "under review":

            review_count += 1

        elif status == "shortlisted":

            shortlisted_count += 1

        elif status == "approved":

            approved_count += 1

        elif status == "rejected":

            rejected_count += 1

    # =========================================================
    # SUMMARY TABLE
    # =========================================================

    summary_data = [
        [
            "TOTAL",
            "PENDING",
            "UNDER REVIEW",
            "SHORTLISTED",
            "APPROVED",
            "REJECTED"
        ],
        [
            str(total_applications),
            str(pending_count),
            str(review_count),
            str(shortlisted_count),
            str(approved_count),
            str(rejected_count)
        ]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[
            46 * mm,
            46 * mm,
            46 * mm,
            46 * mm,
            46 * mm,
            46 * mm
        ]
    )

    summary_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#111827")
                ),

                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),

                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold"
                ),

                (
                    "ALIGN",
                    (0, 0),
                    (-1, -1),
                    "CENTER"
                ),

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),

                (
                    "BACKGROUND",
                    (0, 1),
                    (-1, 1),
                    colors.HexColor("#f8fafc")
                ),

                (
                    "FONTNAME",
                    (0, 1),
                    (-1, 1),
                    "Helvetica-Bold"
                ),

                (
                    "FONTSIZE",
                    (0, 1),
                    (-1, 1),
                    12
                ),

                (
                    "TEXTCOLOR",
                    (0, 1),
                    (-1, 1),
                    colors.HexColor("#111827")
                ),

                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#d1d5db")
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                )
            ]
        )
    )

    story.append(
        summary_table
    )

    story.append(
        Spacer(1, 7 * mm)
    )

    # =========================================================
    # APPLICATION TABLE
    # =========================================================

    table_data = [
        [
            "S/N",
            "APPLICATION NO.",
            "APPLICANT NAME",
            "GENDER",
            "PHONE",
            "EMAIL",
            "STATE",
            "LGA",
            "POSITION",
            "QUALIFICATION",
            "STATUS"
        ]
    ]

    for index, application in enumerate(
        applications,
        start=1
    ):

        first_name = (
            application["first_name"]
            or ""
        )

        middle_name = (
            application["middle_name"]
            or ""
        )

        last_name = (
            application["last_name"]
            or ""
        )

        full_name = " ".join(
            part
            for part in [
                first_name,
                middle_name,
                last_name
            ]
            if part
        )

        status = (
            application["status"]
            or "Pending"
        )

        table_data.append(
            [
                str(index),

                application["application_number"]
                or "—",

                full_name or "—",

                application["gender"]
                or "—",

                application["phone"]
                or "—",

                application["email"]
                or "—",

                application["state"]
                or "—",

                application["lga"]
                or "—",

                application["position_applied"]
                or "—",

                application["highest_qualification"]
                or "—",

                status
            ]
        )

    # =========================================================
    # FORMAT TABLE
    # =========================================================

    formatted_table_data = []

    for row_index, row in enumerate(
        table_data
    ):

        formatted_row = []

        for column_index, value in enumerate(row):

            if row_index == 0:

                formatted_row.append(
                    Paragraph(
                        str(value),
                        header_style
                    )
                )

            else:

                if column_index in [
                    0,
                    1,
                    3,
                    10
                ]:

                    formatted_row.append(
                        Paragraph(
                            str(value),
                            center_body_style
                        )
                    )

                else:

                    formatted_row.append(
                        Paragraph(
                            str(value),
                            body_style
                        )
                    )

        formatted_table_data.append(
            formatted_row
        )

    # =========================================================
    # APPLICATION TABLE
    # =========================================================

    application_table = Table(
        formatted_table_data,
        repeatRows=1,
        colWidths=[
            9 * mm,
            27 * mm,
            40 * mm,
            17 * mm,
            27 * mm,
            43 * mm,
            20 * mm,
            20 * mm,
            31 * mm,
            31 * mm,
            25 * mm
        ]
    )

    application_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#111827")
                ),

                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),

                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.35,
                    colors.HexColor("#d1d5db")
                ),

                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#f8fafc")
                    ]
                ),

                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    4
                ),

                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    4
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                )
            ]
        )
    )

    story.append(
        application_table
    )

    # =========================================================
    # FOOTER
    # =========================================================

    if footer_text:

        story.append(
            Spacer(1, 6 * mm)
        )

        story.append(
            Paragraph(
                footer_text,
                company_info_style
            )
        )

    # =========================================================
    # BUILD PDF
    # =========================================================

    document.build(
        story
    )

    # =========================================================
    # PREPARE DOWNLOAD
    # =========================================================

    buffer.seek(0)

    filename = (
        "applicant_recruitment_report_"
        + datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )
        + ".pdf"
    )

    # =========================================================
    # RETURN PDF
    # =========================================================

    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename
    )

@app.route("/admin/reports/export/excel")
def export_admin_reports_excel():

    # =========================================================
    # CHECK ADMIN LOGIN
    # =========================================================

    if not admin_required():
        return redirect(url_for("admin_login"))


    conn = get_db()

    try:

        with conn.cursor() as cur:

            # =================================================
            # COMPANY SETTINGS
            # =================================================

            cur.execute("""
                SELECT
                    company_name,
                    company_address,
                    company_phone,
                    company_email,
                    logo
                FROM company_settings
                ORDER BY id ASC
                LIMIT 1
            """)

            settings = cur.fetchone()


            # =================================================
            # APPLICATIONS
            # =================================================

            cur.execute("""
                SELECT
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    position_applied,
                    phone,
                    email,
                    gender,
                    state,
                    lga,
                    highest_qualification,
                    status,
                    submitted_at
                FROM applications
                ORDER BY submitted_at DESC NULLS LAST
            """)

            applications = cur.fetchall()

    finally:

        conn.close()


    # =========================================================
    # COMPANY INFORMATION
    # =========================================================

    company_name = (
        settings["company_name"]
        if settings and settings["company_name"]
        else "AV KING VET DRUG VENTURE"
    )

    company_address = (
        settings["company_address"]
        if settings and settings["company_address"]
        else ""
    )

    company_phone = (
        settings["company_phone"]
        if settings and settings["company_phone"]
        else ""
    )

    company_email = (
        settings["company_email"]
        if settings and settings["company_email"]
        else ""
    )

    company_logo = (
        settings["logo"]
        if settings and settings["logo"]
        else None
    )


    # =========================================================
    # CREATE WORKBOOK
    # =========================================================

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Applicant Report"


    # =========================================================
    # PAGE SETTINGS
    # =========================================================

    worksheet.page_setup.orientation = "landscape"

    worksheet.page_setup.paperSize = (
        worksheet.PAPERSIZE_A4
    )

    worksheet.page_setup.fitToWidth = 1

    worksheet.page_setup.fitToHeight = 0

    worksheet.sheet_properties.pageSetUpPr.fitToPage = True

    worksheet.page_margins = PageMargins(

        left=0.25,
        right=0.25,
        top=0.5,
        bottom=0.5,
        header=0.2,
        footer=0.2
    )


    # =========================================================
    # COLORS
    # =========================================================

    dark = "111827"

    white = "FFFFFF"

    light_gray = "F3F4F6"

    border_gray = "D1D5DB"

    text_gray = "4B5563"

    green = "059669"

    orange = "EA580C"

    blue = "2563EB"

    red = "DC2626"


    # =========================================================
    # BORDER
    # =========================================================

    thin_border = Border(

        left=Side(
            style="thin",
            color=border_gray
        ),

        right=Side(
            style="thin",
            color=border_gray
        ),

        top=Side(
            style="thin",
            color=border_gray
        ),

        bottom=Side(
            style="thin",
            color=border_gray
        )
    )


    # =========================================================
    # LOGO
    # =========================================================

    current_row = 1

    if company_logo:

        try:

            logo_path = company_logo

            # ---------------------------------------------
            # Convert relative upload path to filesystem path
            # ---------------------------------------------

            if not os.path.isabs(logo_path):

                logo_path = os.path.join(
                    os.getcwd(),
                    logo_path.lstrip("/")
                )


            if os.path.exists(logo_path):

                logo = XLImage(logo_path)

                logo.width = 75

                logo.height = 75

                worksheet.add_image(
                    logo,
                    "A1"
                )

                current_row = 2

        except Exception:

            pass


    # =========================================================
    # COMPANY NAME
    # =========================================================

    worksheet.merge_cells(
        start_row=1,
        start_column=1,
        end_row=1,
        end_column=10
    )

    company_cell = worksheet.cell(
        row=1,
        column=1
    )

    company_cell.value = company_name

    company_cell.font = Font(
        name="Calibri",
        size=20,
        bold=True,
        color=dark
    )

    company_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    worksheet.row_dimensions[1].height = 30


    # =========================================================
    # COMPANY ADDRESS
    # =========================================================

    worksheet.merge_cells(
        start_row=2,
        start_column=1,
        end_row=2,
        end_column=10
    )

    address_cell = worksheet.cell(
        row=2,
        column=1
    )

    contact_text = company_address


    if company_phone:

        if contact_text:

            contact_text += "  |  "

        contact_text += (
            "Phone: "
            + str(company_phone)
        )


    if company_email:

        if contact_text:

            contact_text += "  |  "

        contact_text += (
            "Email: "
            + str(company_email)
        )


    address_cell.value = contact_text

    address_cell.font = Font(
        name="Calibri",
        size=10,
        color=text_gray
    )

    address_cell.alignment = Alignment(
        horizontal="center",
        vertical="center",
        wrap_text=True
    )

    worksheet.row_dimensions[2].height = 30


    # =========================================================
    # REPORT TITLE
    # =========================================================

    worksheet.merge_cells(
        start_row=4,
        start_column=1,
        end_row=4,
        end_column=10
    )

    title_cell = worksheet.cell(
        row=4,
        column=1
    )

    title_cell.value = (
        "APPLICANT RECRUITMENT REPORT"
    )

    title_cell.font = Font(
        name="Calibri",
        size=16,
        bold=True,
        color=dark
    )

    title_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    worksheet.row_dimensions[4].height = 26


    # =========================================================
    # REPORT SUBTITLE
    # =========================================================

    worksheet.merge_cells(
        start_row=5,
        start_column=1,
        end_row=5,
        end_column=10
    )

    subtitle_cell = worksheet.cell(
        row=5,
        column=1
    )

    subtitle_cell.value = (
        "Complete recruitment application summary"
    )

    subtitle_cell.font = Font(
        name="Calibri",
        size=10,
        italic=True,
        color=text_gray
    )

    subtitle_cell.alignment = Alignment(
        horizontal="center"
    )


    # =========================================================
    # GENERATED DATE
    # =========================================================

    worksheet.merge_cells(
        start_row=6,
        start_column=1,
        end_row=6,
        end_column=10
    )

    generated_cell = worksheet.cell(
        row=6,
        column=1
    )

    generated_cell.value = (
        "Generated: "
        + datetime.now().strftime(
            "%d %B %Y at %I:%M %p"
        )
    )

    generated_cell.font = Font(
        name="Calibri",
        size=9,
        color=text_gray
    )

    generated_cell.alignment = Alignment(
        horizontal="center"
    )


    # =========================================================
    # SUMMARY
    # =========================================================

    total = len(applications)

    pending = sum(
        1
        for row in applications
        if row["status"] == "Pending"
    )

    under_review = sum(
        1
        for row in applications
        if row["status"] == "Under Review"
    )

    shortlisted = sum(
        1
        for row in applications
        if row["status"] == "Shortlisted"
    )

    approved = sum(
        1
        for row in applications
        if row["status"] == "Approved"
    )

    rejected = sum(
        1
        for row in applications
        if row["status"] == "Rejected"
    )


    summary_row = 8


    summary_headers = [

        "TOTAL",
        "PENDING",
        "UNDER REVIEW",
        "SHORTLISTED",
        "APPROVED",
        "REJECTED"

    ]


    summary_values = [

        total,
        pending,
        under_review,
        shortlisted,
        approved,
        rejected

    ]


    summary_columns = [
        1,
        2,
        3,
        4,
        5,
        6
    ]


    for index, column in enumerate(
        summary_columns
    ):

        header = worksheet.cell(
            row=summary_row,
            column=column
        )

        header.value = summary_headers[index]

        header.font = Font(
            name="Calibri",
            size=9,
            bold=True,
            color=white
        )

        header.fill = PatternFill(
            fill_type="solid",
            fgColor=dark
        )

        header.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

        header.border = thin_border


        value = worksheet.cell(
            row=summary_row + 1,
            column=column
        )

        value.value = summary_values[index]

        value.font = Font(
            name="Calibri",
            size=14,
            bold=True,
            color=dark
        )

        value.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

        value.border = thin_border


    worksheet.row_dimensions[
        summary_row
    ].height = 22

    worksheet.row_dimensions[
        summary_row + 1
    ].height = 28


    # =========================================================
    # APPLICATION TABLE
    # =========================================================

    header_row = 11


    headers = [

        "Application Number",
        "Applicant Name",
        "Position Applied",
        "Phone",
        "Email",
        "Gender",
        "State",
        "LGA",
        "Highest Qualification",
        "Status"

    ]


    for column, header_text in enumerate(
        headers,
        start=1
    ):

        cell = worksheet.cell(
            row=header_row,
            column=column
        )

        cell.value = header_text

        cell.font = Font(
            name="Calibri",
            size=10,
            bold=True,
            color=white
        )

        cell.fill = PatternFill(
            fill_type="solid",
            fgColor=dark
        )

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )

        cell.border = thin_border


    worksheet.row_dimensions[
        header_row
    ].height = 32


    # =========================================================
    # APPLICATION DATA
    # =========================================================

    row_number = header_row + 1


    for application in applications:

        full_name = " ".join(

            part

            for part in [

                application["first_name"],
                application["middle_name"],
                application["last_name"]

            ]

            if part
        )


        data = [

            application["application_number"]
            or "—",

            full_name
            or "—",

            application["position_applied"]
            or "—",

            application["phone"]
            or "—",

            application["email"]
            or "—",

            application["gender"]
            or "—",

            application["state"]
            or "—",

            application["lga"]
            or "—",

            application["highest_qualification"]
            or "—",

            application["status"]
            or "Pending"

        ]


        for column, value in enumerate(
            data,
            start=1
        ):

            cell = worksheet.cell(
                row=row_number,
                column=column
            )

            cell.value = value

            cell.font = Font(
                name="Calibri",
                size=9,
                color=dark
            )

            cell.alignment = Alignment(
                vertical="center",
                wrap_text=True
            )

            cell.border = thin_border


            # ---------------------------------------------
            # Status formatting
            # ---------------------------------------------

            if column == 10:

                cell.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

                status = str(value).lower()


                if status == "approved":

                    cell.font = Font(
                        name="Calibri",
                        size=9,
                        bold=True,
                        color=green
                    )


                elif status == "shortlisted":

                    cell.font = Font(
                        name="Calibri",
                        size=9,
                        bold=True,
                        color=green
                    )


                elif status == "rejected":

                    cell.font = Font(
                        name="Calibri",
                        size=9,
                        bold=True,
                        color=red
                    )


                elif status == "under review":

                    cell.font = Font(
                        name="Calibri",
                        size=9,
                        bold=True,
                        color=blue
                    )


                elif status == "pending":

                    cell.font = Font(
                        name="Calibri",
                        size=9,
                        bold=True,
                        color=orange
                    )


        # Alternating row background

        if row_number % 2 == 0:

            for column in range(
                1,
                len(headers) + 1
            ):

                worksheet.cell(
                    row=row_number,
                    column=column
                ).fill = PatternFill(
                    fill_type="solid",
                    fgColor=light_gray
                )


        worksheet.row_dimensions[
            row_number
        ].height = 25


        row_number += 1


    # =========================================================
    # FILTER
    # =========================================================

    if row_number > header_row + 1:

        worksheet.auto_filter.ref = (

            f"A{header_row}:"
            f"J{row_number - 1}"

        )


    # =========================================================
    # FREEZE HEADER
    # =========================================================

    worksheet.freeze_panes = (
        f"A{header_row + 1}"
    )


    # =========================================================
    # COLUMN WIDTHS
    # =========================================================

    widths = {

        "A": 21,
        "B": 28,
        "C": 23,
        "D": 17,
        "E": 30,
        "F": 12,
        "G": 18,
        "H": 20,
        "I": 25,
        "J": 18

    }


    for column, width in widths.items():

        worksheet.column_dimensions[
            column
        ].width = width


    # =========================================================
    # PRINT AREA
    # =========================================================

    if row_number > header_row:

        worksheet.print_area = (
            f"A1:J{row_number - 1}"
        )


    # =========================================================
    # REPEAT HEADER WHEN PRINTING
    # =========================================================

    worksheet.print_title_rows = (
        f"1:{header_row}"
    )


    # =========================================================
    # HEADER / FOOTER
    # =========================================================

    worksheet.oddHeader.center.text = (
        "&B" + company_name
    )

    worksheet.oddFooter.center.text = (
        "Confidential Recruitment Document"
    )

    worksheet.oddFooter.right.text = (
        "Page &P of &N"
    )


    # =========================================================
    # ACTIVE CELL
    # =========================================================

    worksheet.sheet_view.selection[0].activeCell = (
        "A1"
    )

    worksheet.sheet_view.selection[0].sqref = (
        "A1"
    )


    # =========================================================
    # SAVE TO MEMORY
    # =========================================================

    output = io.BytesIO()

    workbook.save(output)

    output.seek(0)


    # =========================================================
    # DOWNLOAD
    # =========================================================

    return send_file(

        output,

        as_attachment=True,

        download_name=(
            "Applicant_Recruitment_Report.xlsx"
        ),

        mimetype=(
            "application/vnd.openxmlformats-officedocument"
            ".spreadsheetml.sheet"
        )
    )

@app.route("/admin/reports")
def admin_reports():

    if not admin_required():
        return redirect(url_for("admin_login"))

    conn = get_db()

    try:

        with conn.cursor() as cur:

            # Total applications
            cur.execute("""
                SELECT COUNT(*) AS total
                FROM applications
            """)
            total = cur.fetchone()["total"]


            # Pending
            cur.execute("""
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Pending'
            """)
            pending = cur.fetchone()["total"]


            # Under Review
            cur.execute("""
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Under Review'
            """)
            under_review = cur.fetchone()["total"]


            # Shortlisted
            cur.execute("""
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Shortlisted'
            """)
            shortlisted = cur.fetchone()["total"]


            # Approved
            cur.execute("""
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Approved'
            """)
            approved = cur.fetchone()["total"]


            # Rejected
            cur.execute("""
                SELECT COUNT(*) AS total
                FROM applications
                WHERE status = 'Rejected'
            """)
            rejected = cur.fetchone()["total"]


            # Applications by position
            cur.execute("""
                SELECT
                    position_applied,
                    COUNT(*) AS total
                FROM applications
                GROUP BY position_applied
                ORDER BY total DESC
            """)

            position_report = cur.fetchall()


            # Applications by gender
            cur.execute("""
                SELECT
                    gender,
                    COUNT(*) AS total
                FROM applications
                GROUP BY gender
                ORDER BY total DESC
            """)

            gender_report = cur.fetchall()


    finally:

        conn.close()


    return render_template(
        "admin_reports.html",

        total=total,
        pending=pending,
        under_review=under_review,
        shortlisted=shortlisted,
        approved=approved,
        rejected=rejected,

        position_report=position_report,
        gender_report=gender_report
        )


def format_date(date_value):

    if not date_value:
        return "Not Available"

    try:

        if isinstance(date_value, datetime):
            return date_value.strftime("%d %B %Y")

        if hasattr(date_value, "strftime"):
            return date_value.strftime("%d %B %Y")

        if isinstance(date_value, str):

            try:
                parsed_date = datetime.fromisoformat(
                    date_value.replace("Z", "+00:00")
                )

                return parsed_date.strftime(
                    "%d %B %Y"
                )

            except ValueError:

                try:
                    parsed_date = datetime.strptime(
                        date_value,
                        "%Y-%m-%d"
                    )

                    return parsed_date.strftime(
                        "%d %B %Y"
                    )

                except ValueError:
                    return date_value

        return str(date_value)

    except Exception:

        app.logger.exception(
            "Error formatting application date"
        )

        return str(date_value)
        
@app.route(
    "/admin/applications/<int:application_id>/biodata/pdf"
)
def download_applicant_biodata(application_id):

    # =========================================================
    # ADMIN LOGIN
    # =========================================================

    if not admin_required():
        return redirect(
            url_for("admin_login")
        )

    # =========================================================
    # IMPORTS
    # =========================================================

    import os
    import html
    import requests

    from io import BytesIO

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle
    )
    from reportlab.lib.units import mm

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        Image,
        HRFlowable
    )

    # =========================================================
    # DATABASE
    # =========================================================

    conn = None

    applicant = None
    settings = None

    try:

        conn = get_db()

        with conn.cursor() as cur:

            # -------------------------------------------------
            # GET APPLICANT
            # -------------------------------------------------

            cur.execute(
                """
                SELECT *
                FROM applications
                WHERE id = %s
                LIMIT 1
                """,
                (application_id,)
            )

            applicant = cur.fetchone()

            # -------------------------------------------------
            # GET COMPANY SETTINGS
            # -------------------------------------------------

            cur.execute(
                """
                SELECT
                    company_name,
                    company_email,
                    company_phone,
                    company_address,
                    company_website,
                    footer_text,
                    logo
                FROM company_settings
                ORDER BY id DESC
                LIMIT 1
                """
            )

            settings = cur.fetchone()

    except Exception:

        app.logger.exception(
            "Error loading applicant biodata for application ID %s",
            application_id
        )

        flash(
            "Unable to load applicant biodata.",
            "error"
        )

        return redirect(
            url_for("admin_applications")
        )

    finally:

        if conn:

            try:
                conn.close()
            except Exception:
                pass

    # =========================================================
    # APPLICANT NOT FOUND
    # =========================================================

    if not applicant:

        flash(
            "Applicant not found.",
            "error"
        )

        return redirect(
            url_for("admin_applications")
        )

    # =========================================================
    # SAFE VALUE HELPER
    # =========================================================

    def value(
        field,
        default="—"
    ):

        try:

            result = applicant[field]

        except (
            KeyError,
            TypeError,
            IndexError
        ):

            result = None

        if result is None:

            return default

        result = str(
            result
        ).strip()

        if not result:

            return default

        return result

    # =========================================================
    # SAFE HTML HELPER
    # =========================================================

    def safe_text(text):

        if text is None:
            return ""

        return (
            html.escape(
                str(text)
            )
            .replace(
                "\n",
                "<br/>"
            )
        )

    # =========================================================
    # COMPANY SETTINGS
    # =========================================================

    if settings:

        try:

            company_name = (
                settings["company_name"]
                or "AV KING VET DRUG VENTURE"
            )

        except Exception:

            company_name = (
                "AV KING VET DRUG VENTURE"
            )

        try:

            company_email = (
                settings["company_email"]
                or ""
            )

        except Exception:

            company_email = ""

        try:

            company_phone = (
                settings["company_phone"]
                or ""
            )

        except Exception:

            company_phone = ""

        try:

            company_address = (
                settings["company_address"]
                or ""
            )

        except Exception:

            company_address = ""

        try:

            company_website = (
                settings["company_website"]
                or ""
            )

        except Exception:

            company_website = ""

        try:

            footer_text = (
                settings["footer_text"]
                or ""
            )

        except Exception:

            footer_text = ""

        try:

            logo_value = (
                settings["logo"]
                or ""
            )

        except Exception:

            logo_value = ""

    else:

        company_name = (
            "AV KING VET DRUG VENTURE"
        )

        company_email = ""
        company_phone = ""
        company_address = ""
        company_website = ""
        footer_text = ""
        logo_value = ""

    # =========================================================
    # IMAGE LOADER
    #
    # Supports:
    #
    # 1. Cloudinary URL
    # 2. Other HTTPS URL
    # 3. /static/...
    # 4. static/...
    # 5. filename stored locally
    #
    # =========================================================

    def load_image(
        image_value,
        label="image"
    ):

        if not image_value:
            return None

        image_value = str(
            image_value
        ).strip()

        if not image_value:
            return None

        # -----------------------------------------------------
        # REMOTE / CLOUDINARY IMAGE
        # -----------------------------------------------------

        if (
            image_value.startswith("http://")
            or
            image_value.startswith("https://")
        ):

            try:

                response = requests.get(
                    image_value,
                    timeout=25,
                    headers={
                        "User-Agent":
                            "AV-KING-Recruitment-Portal/1.0"
                    }
                )

                response.raise_for_status()

                if not response.content:

                    raise ValueError(
                        "Remote image returned empty content."
                    )

                image_buffer = BytesIO(
                    response.content
                )

                image_buffer.seek(0)

                app.logger.info(
                    "%s loaded successfully from remote URL.",
                    label
                )

                return image_buffer

            except Exception:

                app.logger.exception(
                    "Unable to load %s from URL: %s",
                    label,
                    image_value
                )

                return None

        # -----------------------------------------------------
        # LOCAL FILE
        # -----------------------------------------------------

        if image_value.startswith(
            "/static/"
        ):

            local_path = os.path.join(
                app.root_path,
                image_value.lstrip("/")
            )

        elif image_value.startswith(
            "static/"
        ):

            local_path = os.path.join(
                app.root_path,
                image_value
            )

        else:

            local_path = os.path.join(
                app.root_path,
                "static",
                "uploads",
                os.path.basename(
                    image_value
                )
            )

        local_path = os.path.abspath(
            local_path
        )

        if not os.path.isfile(
            local_path
        ):

            app.logger.warning(
                "%s not found locally: %s",
                label,
                local_path
            )

            return None

        try:

            with open(
                local_path,
                "rb"
            ) as file:

                image_buffer = BytesIO(
                    file.read()
                )

            image_buffer.seek(0)

            app.logger.info(
                "%s loaded successfully from local file.",
                label
            )

            return image_buffer

        except Exception:

            app.logger.exception(
                "Unable to read %s: %s",
                label,
                local_path
            )

            return None

    # =========================================================
    # LOAD COMPANY LOGO
    # =========================================================

    logo_buffer = load_image(
        logo_value,
        "Company logo"
    )

    # =========================================================
    # LOAD APPLICANT PASSPORT
    #
    # Your database should contain the Cloudinary URL in
    # passport_filename.
    #
    # If your actual column is "passport", change the field
    # below from passport_filename to passport.
    #
    # =========================================================

    passport_value = value(
        "passport_filename",
        ""
    )

    if passport_value == "—":

        passport_value = ""

    passport_buffer = load_image(
        passport_value,
        "Applicant passport"
    )

    # =========================================================
    # PDF BUFFER
    # =========================================================

    buffer = BytesIO()

    # =========================================================
    # PDF DOCUMENT
    # =========================================================

    document = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=15 * mm,

        leftMargin=15 * mm,

        topMargin=12 * mm,

        bottomMargin=18 * mm
    )

    # =========================================================
    # STYLES
    # =========================================================

    styles = getSampleStyleSheet()

    # ---------------------------------------------------------
    # COMPANY NAME
    # ---------------------------------------------------------

    company_style = ParagraphStyle(
        "CompanyStyle",

        parent=styles["Normal"],

        fontName="Helvetica-Bold",

        fontSize=14,

        leading=17,

        alignment=TA_CENTER,

        textColor=colors.HexColor(
            "#111827"
        ),

        spaceAfter=2
    )

    # ---------------------------------------------------------
    # COMPANY INFORMATION
    # ---------------------------------------------------------

    company_info_style = ParagraphStyle(
        "CompanyInfo",

        parent=styles["Normal"],

        fontName="Helvetica",

        fontSize=7.5,

        leading=10,

        alignment=TA_CENTER,

        textColor=colors.HexColor(
            "#4b5563"
        )
    )

    # ---------------------------------------------------------
    # MAIN TITLE
    # ---------------------------------------------------------

    title_style = ParagraphStyle(
        "TitleStyle",

        parent=styles["Normal"],

        fontName="Helvetica-Bold",

        fontSize=15,

        leading=19,

        alignment=TA_CENTER,

        textColor=colors.HexColor(
            "#111827"
        )
    )

    # ---------------------------------------------------------
    # SECTION HEADER
    # ---------------------------------------------------------

    section_style = ParagraphStyle(
        "SectionStyle",

        parent=styles["Normal"],

        fontName="Helvetica-Bold",

        fontSize=9,

        leading=11,

        textColor=colors.white
    )

    # ---------------------------------------------------------
    # LABEL
    # ---------------------------------------------------------

    label_style = ParagraphStyle(
        "LabelStyle",

        parent=styles["Normal"],

        fontName="Helvetica-Bold",

        fontSize=7.5,

        leading=10,

        textColor=colors.HexColor(
            "#374151"
        )
    )

    # ---------------------------------------------------------
    # DATA
    # ---------------------------------------------------------

    data_style = ParagraphStyle(
        "DataStyle",

        parent=styles["Normal"],

        fontName="Helvetica",

        fontSize=8.5,

        leading=11,

        textColor=colors.HexColor(
            "#111827"
        )
    )

    # ---------------------------------------------------------
    # SMALL
    # ---------------------------------------------------------

    small_style = ParagraphStyle(
        "SmallStyle",

        parent=styles["Normal"],

        fontName="Helvetica",

        fontSize=7.5,

        leading=10,

        textColor=colors.HexColor(
            "#6b7280"
        )
    )

    # =========================================================
    # STORY
    # =========================================================

    story = []

    # =========================================================
    # COMPANY LOGO - LEFT
    # =========================================================

    if logo_buffer:

        try:

            logo_buffer.seek(0)

            header_logo = Image(

                logo_buffer,

                width=30 * mm,

                height=30 * mm,

                kind="proportional"
            )

        except Exception:

            app.logger.exception(
                "Unable to create company logo image."
            )

            header_logo = Paragraph(
                "AV KING",
                company_style
            )

    else:

        header_logo = Paragraph(
            "AV KING",
            company_style
        )

    # =========================================================
    # APPLICANT PASSPORT - RIGHT
    # =========================================================

    if passport_buffer:

        try:

            passport_buffer.seek(0)

            header_passport = Image(

                passport_buffer,

                width=30 * mm,

                height=38 * mm,

                kind="proportional"
            )

        except Exception:

            app.logger.exception(
                "Unable to create applicant passport image."
            )

            header_passport = Paragraph(
                "PASSPORT<br/>PHOTO",
                small_style
            )

    else:

        header_passport = Paragraph(
            "PASSPORT<br/>PHOTO",
            small_style
        )

    # =========================================================
    # COMPANY INFORMATION - CENTER
    # =========================================================

    company_details = []

    company_details.append(
        Paragraph(
            safe_text(company_name),
            company_style
        )
    )

    if company_address:

        company_details.append(
            Paragraph(
                safe_text(company_address),
                company_info_style
            )
        )

    if company_phone:

        company_details.append(
            Paragraph(
                "Phone: "
                + safe_text(company_phone),
                company_info_style
            )
        )

    if company_email:

        company_details.append(
            Paragraph(
                "Email: "
                + safe_text(company_email),
                company_info_style
            )
        )

    if company_website:

        company_details.append(
            Paragraph(
                safe_text(company_website),
                company_info_style
            )
        )

    # =========================================================
    # PROFESSIONAL HEADER
    #
    # LEFT:
    # COMPANY LOGO
    #
    # CENTER:
    # COMPANY DETAILS
    #
    # RIGHT:
    # APPLICANT PASSPORT
    #
    # =========================================================

    header_table = Table(

        [
            [
                header_logo,
                company_details,
                header_passport
            ]
        ],

        colWidths=[
            40 * mm,
            100 * mm,
            40 * mm
        ],

        hAlign="CENTER"
    )

    header_table.setStyle(
        TableStyle(
            [

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP"
                ),

                # -------------------------------------------------
                # LEFT LOGO
                # -------------------------------------------------

                (
                    "ALIGN",
                    (0, 0),
                    (0, 0),
                    "LEFT"
                ),

                # -------------------------------------------------
                # CENTER COMPANY DETAILS
                # -------------------------------------------------

                (
                    "ALIGN",
                    (1, 0),
                    (1, 0),
                    "CENTER"
                ),

                # -------------------------------------------------
                # RIGHT PASSPORT
                # -------------------------------------------------

                (
                    "ALIGN",
                    (2, 0),
                    (2, 0),
                    "RIGHT"
                ),

                # -------------------------------------------------
                # PADDING
                # -------------------------------------------------

                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    0
                ),

                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    0
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    0
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    0
                )
            ]
        )
    )

    story.append(
        header_table
    )

    story.append(
        Spacer(
            1,
            5 * mm
        )
    )

    # =========================================================
    # HEADER LINE
    # =========================================================

    story.append(
        HRFlowable(
            width="100%",

            thickness=1,

            color=colors.HexColor(
                "#d1d5db"
            )
        )
    )

    story.append(
        Spacer(
            1,
            4 * mm
        )
    )

    # =========================================================
    # TITLE
    # =========================================================

    story.append(
        Paragraph(
            "APPLICANT BIODATA",
            title_style
        )
    )

    story.append(
        Spacer(
            1,
            2 * mm
        )
    )

    story.append(
        Paragraph(
            (
                "Application No.: "
                "<b>"
                + safe_text(
                    value(
                        "application_number"
                    )
                )
                + "</b>"
            ),
            company_info_style
        )
    )

    story.append(
        Spacer(
            1,
            5 * mm
        )
    )

    # =========================================================
    # SECTION HEADER FUNCTION
    # =========================================================

    def section_header(title):

        table = Table(

            [
                [
                    Paragraph(
                        safe_text(title),
                        section_style
                    )
                ]
            ],

            colWidths=[
                180 * mm
            ]
        )

        table.setStyle(
            TableStyle(
                [

                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        colors.HexColor(
                            "#111827"
                        )
                    ),

                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        7
                    ),

                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        7
                    ),

                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        6
                    ),

                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        6
                    )
                ]
            )
        )

        story.append(
            table
        )

        story.append(
            Spacer(
                1,
                2 * mm
            )
        )

    # =========================================================
    # INFORMATION TABLE FUNCTION
    # =========================================================

    def information_table(rows):

        table_data = []

        for label, data in rows:

            table_data.append(
                [

                    Paragraph(
                        safe_text(label),
                        label_style
                    ),

                    Paragraph(
                        safe_text(data),
                        data_style
                    )
                ]
            )

        table = Table(

            table_data,

            colWidths=[
                48 * mm,
                132 * mm
            ],

            repeatRows=0
        )

        table.setStyle(
            TableStyle(
                [

                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.4,
                        colors.HexColor(
                            "#d1d5db"
                        )
                    ),

                    (
                        "BACKGROUND",
                        (0, 0),
                        (0, -1),
                        colors.HexColor(
                            "#f3f4f6"
                        )
                    ),

                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "TOP"
                    ),

                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        6
                    ),

                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        6
                    ),

                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        6
                    ),

                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        6
                    )
                ]
            )
        )

        story.append(
            table
        )

        story.append(
            Spacer(
                1,
                5 * mm
            )
        )

    # =========================================================
    # APPLICATION INFORMATION
    # =========================================================

    section_header(
        "APPLICATION INFORMATION"
    )

    created_at = value(
        "created_at",
        ""
    )

    if created_at:

        try:

            formatted_created_at = format_date(
                created_at
            )

        except Exception:

            formatted_created_at = created_at

    else:

        formatted_created_at = "—"

    information_table(
        [

            (
                "Application Number",
                value(
                    "application_number"
                )
            ),

            (
                "Position Applied For",
                value(
                    "position_applied"
                )
            ),

            (
                "Application Date",
                formatted_created_at
            ),

            (
                "Application Status",
                value(
                    "status",
                    "Pending"
                )
            )
        ]
    )

    # =========================================================
    # PERSONAL INFORMATION
    # =========================================================

    section_header(
        "PERSONAL INFORMATION"
    )

    first_name = value(
        "first_name",
        ""
    )

    middle_name = value(
        "middle_name",
        ""
    )

    last_name = value(
        "last_name",
        ""
    )

    name_parts = []

    for part in [
        first_name,
        middle_name,
        last_name
    ]:

        if part and part != "—":

            name_parts.append(
                part.strip()
            )

    full_name = " ".join(
        name_parts
    )

    if not full_name:

        full_name = "—"

    information_table(
        [

            (
                "Full Name",
                full_name
            ),

            (
                "Gender",
                value(
                    "gender"
                )
            ),

            (
                "Date of Birth",
                value(
                    "date_of_birth"
                )
            ),

            (
                "Phone Number",
                value(
                    "phone"
                )
            ),

            (
                "Email Address",
                value(
                    "email"
                )
            ),

            (
                "Residential Address",
                value(
                    "address"
                )
            ),

            (
                "State",
                value(
                    "state"
                )
            ),

            (
                "Local Government Area",
                value(
                    "lga"
                )
            )
        ]
    )

    # =========================================================
    # EDUCATION & QUALIFICATION
    # =========================================================

    section_header(
        "EDUCATION & QUALIFICATION"
    )

    information_table(
        [

            (
                "Highest Qualification",
                value(
                    "highest_qualification"
                )
            ),

            (
                "Course of Study",
                value(
                    "course_of_study"
                )
            ),

            (
                "Institution",
                value(
                    "institution"
                )
            ),

            (
                "Graduation Year",
                value(
                    "graduation_year"
                )
            )
        ]
    )

    # =========================================================
    # WORK EXPERIENCE
    # =========================================================

    section_header(
        "WORK EXPERIENCE"
    )

    information_table(
        [

            (
                "Previous Employer",
                value(
                    "previous_employer"
                )
            ),

            (
                "Previous Position",
                value(
                    "previous_position"
                )
            ),

            (
                "Work Experience",
                value(
                    "work_experience"
                )
            )
        ]
    )

    # =========================================================
    # APPLICATION STATEMENT
    # =========================================================

    section_header(
        "APPLICATION STATEMENT"
    )

    information_table(
        [

            (
                "Reason for Applying",
                value(
                    "reason_for_applying"
                )
            ),

            (
                "Additional Information",
                value(
                    "additional_information"
                )
            )
        ]
    )

    # =========================================================
    # SUBMITTED DOCUMENTS
    # =========================================================

    section_header(
        "SUBMITTED DOCUMENTS"
    )

    information_table(
        [

            (
                "Passport Photograph",
                value(
                    "passport_filename"
                )
            ),

            (
                "Curriculum Vitae",
                value(
                    "cv_filename"
                )
            ),

            (
                "Qualification Document",
                value(
                    "qualification_filename"
                )
            )
        ]
    )

    # =========================================================
    # DECLARATION
    # =========================================================

    section_header(
        "APPLICANT DECLARATION"
    )

    declaration_text = (
        "I confirm that the information provided in this "
        "application is true and correct to the best of my "
        "knowledge. I understand that any false or misleading "
        "information may affect the consideration of my "
        "application."
    )

    declaration_table = Table(

        [
            [
                Paragraph(
                    declaration_text,
                    data_style
                )
            ]
        ],

        colWidths=[
            180 * mm
        ]
    )

    declaration_table.setStyle(
        TableStyle(
            [

                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor(
                        "#d1d5db"
                    )
                ),

                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor(
                        "#f9fafb"
                    )
                ),

                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),

                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                )
            ]
        )
    )

    story.append(
        declaration_table
    )

    story.append(
        Spacer(
            1,
            12 * mm
        )
    )

    # =========================================================
    # OFFICIAL USE
    # =========================================================

    section_header(
        "FOR OFFICIAL USE ONLY"
    )

    official_use_table = Table(

        [

            [

                Paragraph(
                    "<b>Application Reviewed By:</b>",
                    label_style
                ),

                Paragraph(
                    "________________________________________",
                    data_style
                )
            ],

            [

                Paragraph(
                    "<b>Review Date:</b>",
                    label_style
                ),

                Paragraph(
                    "________________________________________",
                    data_style
                )
            ],

            [

                Paragraph(
                    "<b>Decision:</b>",
                    label_style
                ),

                Paragraph(
                    "Approved     Shortlisted     "
                    "Rejected     Pending",
                    data_style
                )
            ],

            [

                Paragraph(
                    "<b>Comments:</b>",
                    label_style
                ),

                Paragraph(
                    "________________________________________"
                    "<br/>"
                    "________________________________________"
                    "<br/>"
                    "________________________________________",
                    data_style
                )
            ]
        ],

        colWidths=[
            48 * mm,
            132 * mm
        ]
    )

    official_use_table.setStyle(
        TableStyle(
            [

                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor(
                        "#d1d5db"
                    )
                ),

                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.HexColor(
                        "#f3f4f6"
                    )
                ),

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP"
                ),

                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),

                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                )
            ]
        )
    )

    story.append(
        official_use_table
    )

    story.append(
        Spacer(
            1,
            10 * mm
        )
    )

    # =========================================================
    # FOOTER
    # =========================================================

    story.append(
        HRFlowable(
            width="100%",

            thickness=0.7,

            color=colors.HexColor(
                "#d1d5db"
            )
        )
    )

    story.append(
        Spacer(
            1,
            3 * mm
        )
    )

    if footer_text:

        footer_content = str(
            footer_text
        )

    else:

        footer_content = (
            f"{company_name} — "
            "Applicant Recruitment Portal"
        )

    story.append(
        Paragraph(
            safe_text(
                footer_content
            ),
            company_info_style
        )
    )

    story.append(
        Spacer(
            1,
            2 * mm
        )
    )

    story.append(
        Paragraph(
            "This document was generated electronically "
            "from the recruitment portal.",
            small_style
        )
    )

    # =========================================================
    # BUILD PDF
    # =========================================================

    try:

        document.build(
            story
        )

    except Exception:

        app.logger.exception(
            "Error generating applicant biodata PDF "
            "for application ID %s",
            application_id
        )

        flash(
            "Unable to generate applicant biodata PDF.",
            "error"
        )

        return redirect(
            url_for(
                "admin_applications"
            )
        )

    # =========================================================
    # PREPARE PDF
    # =========================================================

    buffer.seek(0)

    # =========================================================
    # SAFE APPLICATION NUMBER
    # =========================================================

    safe_application_number = value(
        "application_number",
        f"APP-{application_id}"
    )

    safe_application_number = (
        safe_application_number
        .replace(
            "/",
            "-"
        )
        .replace(
            "\\",
            "-"
        )
        .replace(
            " ",
            "_"
        )
    )

    # =========================================================
    # FILE NAME
    # =========================================================

    filename = (
        f"{safe_application_number}_"
        f"Applicant_Biodata.pdf"
    )

    # =========================================================
    # RETURN PDF
    # =========================================================

    return send_file(

        buffer,

        mimetype="application/pdf",

        as_attachment=True,

        download_name=filename
    )
# ============================================================
# APPLICANT ATTENDANCE
# Applicant clocks in/out from their own portal
# Location must be within the company's configured radius
# ============================================================

from datetime import datetime, date
import math


# ============================================================
# HELPER: DISTANCE BETWEEN TWO GPS COORDINATES
# Returns distance in metres
# ============================================================
import math


def calculate_distance_meters(
    lat1,
    lon1,
    lat2,
    lon2
):
    """
    Calculate the straight-line distance between
    two GPS coordinates in metres.
    """

    lat1 = float(lat1)
    lon1 = float(lon1)
    lat2 = float(lat2)
    lon2 = float(lon2)

    earth_radius = 6371000

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)

    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_lat / 2) ** 2
        +
        math.cos(lat1_rad)
        * math.cos(lat2_rad)
        * math.sin(delta_lon / 2) ** 2
    )

    # Protect against tiny floating-point errors
    a = max(0, min(1, a))

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return earth_radius * c


# ============================================================
# HELPER: GET TODAY'S ATTENDANCE
# ============================================================

def get_today_attendance(
    worker_id
):

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT *
                FROM attendance

                WHERE worker_id = %s
                AND attendance_date = CURRENT_DATE

                LIMIT 1
                """,
                (worker_id,)
            )

            return cur.fetchone()

    finally:

        conn.close()


# ============================================================
# APPLICANT ATTENDANCE PAGE
# ============================================================
# =========================================================
# APPLICANT ATTENDANCE PAGE
# =========================================================
# =========================================================
# APPLICANT ATTENDANCE PAGE
# =========================================================

@app.route("/applicant/attendance")
def applicant_attendance():

    from datetime import datetime, time

    # =====================================================
    # NIGERIA TIMEZONE
    # =====================================================

    nigeria_now = get_nigeria_now()
    nigeria_today = nigeria_now.date()

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    applicant_id = session.get("applicant_id")

    if not applicant_id:

        return redirect(
            url_for("applicant_login")
        )

    # =====================================================
    # DEFAULT VALUES
    #
    # Prevent variables from being undefined if a
    # database error occurs.
    # =====================================================

    conn = None

    applicant = None
    settings = None
    today_attendance = None
    attendance_history = []

    # =====================================================
    # DATABASE
    # =====================================================

    try:

        conn = get_db()

        with conn.cursor() as cur:

            # =================================================
            # GET APPLICANT
            # =================================================
            cur.execute(
                """
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    position_applied,
                    status,
                    portal_active,
            
                    work_resumption_time,
                    work_grace_minutes,
                    late_deduction_amount,
                    late_deduction_enabled
            
                FROM applications
            
                WHERE id = %s
            
                LIMIT 1
                """,
                (
                    applicant_id,
                )
            )
            
            applicant = cur.fetchone()

            # =================================================
            # APPLICANT NOT FOUND
            # =================================================

            if not applicant:

                session.clear()

                flash(
                    "Applicant account not found.",
                    "error"
                )

                return redirect(
                    url_for("applicant_login")
                )

            # =================================================
            # APPROVAL CHECK
            # =================================================

            applicant_status = str(
                applicant["status"] or ""
            ).strip().lower()

            if applicant_status != "approved":

                flash(
                    "Attendance is available only to approved applicants.",
                    "error"
                )

                return redirect(
                    url_for("applicant_portal")
                )

            # =================================================
            # PORTAL ACTIVE CHECK
            # =================================================

            portal_active = applicant["portal_active"]

            if not portal_active:

                flash(
                    "Your applicant portal has been disabled.",
                    "error"
                )

                session.clear()

                return redirect(
                    url_for("applicant_login")
                )

            # =================================================
            # GET ATTENDANCE SETTINGS
            # =================================================

            cur.execute(
                """
                SELECT
                    id,

                    attendance_enabled,

                    company_latitude,
                    company_longitude,

                    attendance_radius,

                    clock_in_start,
                    clock_in_end,

                    clock_out_start,
                    clock_out_end,

                    late_after_minutes,
                    early_before_minutes

                FROM company_settings

                ORDER BY id ASC

                LIMIT 1
                """
            )

            settings = cur.fetchone()

            # =================================================
            # TODAY'S ATTENDANCE
            #
            # IMPORTANT:
            # Do NOT use CURRENT_DATE because PostgreSQL's
            # timezone may not be Africa/Lagos.
            #
            # We explicitly use Nigeria's date.
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    worker_id,
                    attendance_date,

                    clock_in,
                    clock_out,

                    total_hours,

                    status,

                    clock_in_latitude,
                    clock_in_longitude,

                    clock_out_latitude,
                    clock_out_longitude,

                    clock_in_location_verified,
                    clock_out_location_verified,

                    created_at,
                    updated_at

                FROM attendance

                WHERE worker_id = %s

                AND attendance_date = %s

                ORDER BY id DESC

                LIMIT 1
                """,
                (
                    applicant_id,
                    nigeria_today
                )
            )

            today_attendance = cur.fetchone()

            # =================================================
            # ATTENDANCE HISTORY
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    attendance_date,

                    clock_in,
                    clock_out,

                    total_hours,

                    status,

                    clock_in_location_verified,
                    clock_out_location_verified

                FROM attendance

                WHERE worker_id = %s

                ORDER BY
                    attendance_date DESC,
                    id DESC

                LIMIT 30
                """,
                (
                    applicant_id,
                )
            )

            attendance_history = cur.fetchall()

    except Exception:

        app.logger.exception(
            "Error loading applicant attendance"
        )

        flash(
            "Unable to load attendance information. Please try again.",
            "error"
        )

    finally:

        if conn is not None:

            try:
                conn.close()
            except Exception:
                pass

    # =====================================================
    # RENDER
    # =====================================================

    return render_template(
        "applicant_attendance.html",

        application=applicant,

        applicant=applicant,

        attendance=today_attendance,

        today_attendance=today_attendance,

        settings=settings,

        attendance_history=attendance_history,

        nigeria_now=nigeria_now,

        nigeria_today=nigeria_today
    )


# =========================================================
# APPLICANT CLOCK IN
# =========================================================

@app.route(
    "/applicant/attendance/clock-in",
    methods=["POST"]
)
def applicant_clock_in():

    from datetime import time

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    applicant_id = session.get("applicant_id")

    if not applicant_id:

        return jsonify({
            "success": False,
            "message": (
                "Your applicant session has expired. "
                "Please log in again."
            )
        }), 401

    # =====================================================
    # NIGERIA TIME
    # =====================================================

    nigeria_now = get_nigeria_now()

    nigeria_date = nigeria_now.date()

    nigeria_time = nigeria_now.time()

    # =====================================================
    # GPS INPUT
    # =====================================================

    latitude_raw = (
        request.form.get(
            "latitude",
            ""
        ) or ""
    ).strip()

    longitude_raw = (
        request.form.get(
            "longitude",
            ""
        ) or ""
    ).strip()

    # =====================================================
    # CONVERT GPS
    # =====================================================

    try:

        latitude = float(
            latitude_raw
        )

        longitude = float(
            longitude_raw
        )

    except (
        ValueError,
        TypeError
    ):

        return jsonify({
            "success": False,
            "message": (
                "Unable to determine your location. "
                "Please allow location access and try again."
            )
        }), 400

    # =====================================================
    # VALIDATE GPS
    # =====================================================

    if not (-90 <= latitude <= 90):

        return jsonify({
            "success": False,
            "message": (
                "Invalid latitude received from your device."
            )
        }), 400

    if not (-180 <= longitude <= 180):

        return jsonify({
            "success": False,
            "message": (
                "Invalid longitude received from your device."
            )
        }), 400

    # =====================================================
    # DATABASE
    # =====================================================

    conn = None

    try:

        conn = get_db()

        with conn.cursor() as cur:

            # =================================================
            # GET APPLICANT
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    first_name,
                    last_name,
                    status,
                    portal_active,
                    work_resumption_time,
                    work_grace_minutes,
                    late_deduction_amount,
                    late_deduction_enabled

                FROM applications

                WHERE id = %s

                LIMIT 1
                """,
                (
                    applicant_id,
                )
            )

            applicant = cur.fetchone()

            # =================================================
            # APPLICANT NOT FOUND
            # =================================================

            if not applicant:

                return jsonify({
                    "success": False,
                    "message": "Applicant account not found."
                }), 404

            # =================================================
            # APPROVAL
            # =================================================

            applicant_status = str(
                applicant["status"] or ""
            ).strip().lower()

            if applicant_status != "approved":

                return jsonify({
                    "success": False,
                    "message": (
                        "Only approved applicants can "
                        "clock attendance."
                    )
                }), 403

            # =================================================
            # PORTAL ACTIVE
            # =================================================

            if not applicant["portal_active"]:

                return jsonify({
                    "success": False,
                    "message": (
                        "Your applicant portal has been disabled."
                    )
                }), 403

            # =================================================
            # GET SETTINGS
            # =================================================

            cur.execute(
                """
                SELECT
                    attendance_enabled,

                    company_latitude,
                    company_longitude,

                    attendance_radius,

                    clock_in_start,
                    clock_in_end,

                    clock_out_start,
                    clock_out_end,

                    late_after_minutes,
                    early_before_minutes

                FROM company_settings

                ORDER BY id ASC

                LIMIT 1
                """
            )

            settings = cur.fetchone()

            if not settings:

                return jsonify({
                    "success": False,
                    "message": (
                        "Attendance settings have not "
                        "been configured."
                    )
                }), 400

            # =================================================
            # ATTENDANCE ENABLED
            # =================================================

            if not settings["attendance_enabled"]:

                return jsonify({
                    "success": False,
                    "message": (
                        "Attendance is currently disabled "
                        "by the administrator."
                    )
                }), 403

            # =================================================
            # COMPANY LOCATION
            # =================================================

            company_latitude = (
                settings["company_latitude"]
            )

            company_longitude = (
                settings["company_longitude"]
            )

            if (
                company_latitude is None
                or company_longitude is None
            ):

                return jsonify({
                    "success": False,
                    "message": (
                        "The company attendance location "
                        "has not been configured."
                    )
                }), 400

            # =================================================
            # ATTENDANCE RADIUS
            # =================================================

            try:

                radius = int(
                    settings["attendance_radius"]
                    or 200
                )

            except (
                ValueError,
                TypeError
            ):

                radius = 200

            if radius <= 0:

                radius = 200

            # =================================================
            # CLOCK-IN WINDOW
            # =================================================

            clock_in_start = normalize_db_time(
                settings["clock_in_start"],
                time(6, 0)
            )

            clock_in_end = normalize_db_time(
                settings["clock_in_end"],
                time(10, 0)
            )

            # =================================================
            # CHECK CLOCK-IN WINDOW
            # =================================================

            if not is_time_in_window(
                nigeria_time,
                clock_in_start,
                clock_in_end
            ):

                return jsonify({
                    "success": False,

                    "message": (
                        "Clock-in is not currently available. "
                        f"Clock-in window is "
                        f"{clock_in_start.strftime('%I:%M %p')} "
                        f"to "
                        f"{clock_in_end.strftime('%I:%M %p')}."
                    ),

                    "current_time": (
                        nigeria_now.strftime(
                            "%I:%M:%S %p"
                        )
                    ),

                    "clock_in_start": (
                        clock_in_start.strftime(
                            "%I:%M %p"
                        )
                    ),

                    "clock_in_end": (
                        clock_in_end.strftime(
                            "%I:%M %p"
                        )
                    ),

                    "timezone": "Africa/Lagos"

                }), 403

            # =================================================
            # CALCULATE GPS DISTANCE
            # =================================================

            distance = calculate_distance_meters(
                latitude,
                longitude,
                float(company_latitude),
                float(company_longitude)
            )

            # =================================================
            # LOCATION CHECK
            # =================================================

            if distance > radius:

                return jsonify({
                    "success": False,

                    "message": (
                        "You are outside the company "
                        "attendance area. "
                        f"Distance: {round(distance)} metres. "
                        f"Allowed radius: {radius} metres."
                    ),

                    "distance": round(distance),

                    "allowed_radius": radius,

                    "timezone": "Africa/Lagos"

                }), 403

            # =================================================
            # FIND TODAY'S RECORD
            #
            # IMPORTANT:
            # Use Nigeria date rather than CURRENT_DATE.
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    clock_in,
                    clock_out,
                    status

                FROM attendance

                WHERE worker_id = %s

                AND attendance_date = %s

                ORDER BY id DESC

                LIMIT 1
                """,
                (
                    applicant_id,
                    nigeria_date
                )
            )

            existing = cur.fetchone()

            # =================================================
            # ALREADY CLOCKED IN
            # =================================================

            if (
                existing
                and existing["clock_in"] is not None
            ):

                existing_time = (
                    existing["clock_in"]
                )

                if hasattr(
                    existing_time,
                    "strftime"
                ):

                    formatted_time = (
                        existing_time.strftime(
                            "%I:%M %p"
                        )
                    )

                else:

                    formatted_time = str(
                        existing_time
                    )

                return jsonify({
                    "success": False,

                    "already_clocked_in": True,

                    "message": (
                        "You have already clocked in today."
                    ),

                    "clock_in": formatted_time,

                    "timezone": "Africa/Lagos"

                }), 409

            # =================================================
            # CALCULATE LATE STATUS
            # =================================================

            # =================================================
            # INDIVIDUAL WORKER LATE-ARRIVAL CALCULATION
            # =================================================

            scheduled_time = normalize_db_time(
                applicant["work_resumption_time"],
                clock_in_start
            )

            try:
                grace_minutes = int(
                    applicant["work_grace_minutes"]
                    if applicant["work_grace_minutes"] is not None
                    else 15
                )
            except (ValueError, TypeError):
                grace_minutes = 15

            grace_minutes = max(0, min(grace_minutes, 240))

            scheduled_datetime = datetime.combine(
                nigeria_date,
                scheduled_time
            )

            allowed_datetime = (
                scheduled_datetime
                + timedelta(minutes=grace_minutes)
            )

            actual_datetime = datetime.combine(
                nigeria_date,
                nigeria_time
            )

            seconds_late = (
                actual_datetime - allowed_datetime
            ).total_seconds()

            late_minutes = max(
                0,
                int(seconds_late // 60)
            )

            is_late = actual_datetime > allowed_datetime

            attendance_status = (
                "Late" if is_late else "Present"
            )

            try:
                daily_late_deduction = float(
                    applicant["late_deduction_amount"] or 0
                )
            except (ValueError, TypeError):
                daily_late_deduction = 0

            deduction_enabled = bool(
                applicant["late_deduction_enabled"]
            )

            # =================================================
            # DATABASE TIMESTAMP
            # =================================================

            db_clock_in = nigeria_now.replace(
                tzinfo=None
            )

            # =================================================
            # DATABASE TIMESTAMP
            #
            # Store Nigeria wall-clock time as naive
            # timestamp because the attendance columns
            # are currently TIMESTAMP.
            # =================================================

            db_clock_in = (
                nigeria_now.replace(
                    tzinfo=None
                )
            )

            # =================================================
            # SAVE ATTENDANCE
            # =================================================

            if existing:

                cur.execute(
                    """
                    UPDATE attendance

                    SET
                        clock_in = %s,

                        clock_in_latitude = %s,

                        clock_in_longitude = %s,

                        clock_in_location_verified = TRUE,

                        status = %s,

                        updated_at = %s

                    WHERE id = %s
                    """,
                    (
                        db_clock_in,

                        latitude,
                        longitude,

                        attendance_status,

                        db_clock_in,

                        existing["id"]
                    )
                )

            else:

                cur.execute(
                    """
                    INSERT INTO attendance
                    (
                        worker_id,
                        attendance_date,

                        clock_in,

                        clock_in_latitude,
                        clock_in_longitude,

                        clock_in_location_verified,

                        status,

                        created_at,
                        updated_at
                    )

                    VALUES
                    (
                        %s,
                        %s,

                        %s,

                        %s,
                        %s,

                        TRUE,

                        %s,

                        %s,
                        %s
                    )
                    """,
                    (
                        applicant_id,
                        nigeria_date,

                        db_clock_in,

                        latitude,
                        longitude,

                        attendance_status,

                        db_clock_in,
                        db_clock_in
                    )
                )

            # =================================================
            # RECORD AUTOMATIC LATE DEDUCTION
            # =================================================

            deduction_recorded = False

            if (
                is_late
                and deduction_enabled
                and daily_late_deduction > 0
            ):

                allowed_arrival_time = (
                    allowed_datetime.time()
                )

                cur.execute(
                    """
                    INSERT INTO late_deductions
                    (
                        application_id,
                        attendance_date,
                        scheduled_time,
                        grace_minutes,
                        allowed_arrival_time,
                        actual_clock_in,
                        minutes_late,
                        deduction_amount
                    )
                    VALUES
                    (
                        %s, %s, %s, %s,
                        %s, %s, %s, %s
                    )
                    ON CONFLICT
                    (application_id, attendance_date)
                    DO UPDATE SET
                        scheduled_time = EXCLUDED.scheduled_time,
                        grace_minutes = EXCLUDED.grace_minutes,
                        allowed_arrival_time = EXCLUDED.allowed_arrival_time,
                        actual_clock_in = EXCLUDED.actual_clock_in,
                        minutes_late = EXCLUDED.minutes_late,
                        deduction_amount = EXCLUDED.deduction_amount
                    WHERE late_deductions.payroll_id IS NULL
                    """,
                    (
                        applicant_id,
                        nigeria_date,
                        scheduled_time,
                        grace_minutes,
                        allowed_arrival_time,
                        db_clock_in,
                        late_minutes,
                        daily_late_deduction
                    )
                )

                deduction_recorded = (
                    cur.rowcount == 1
                )

                # =================================================
                # UPDATE EXISTING UNPAID PAYROLL AUTOMATICALLY
                # =================================================

                if is_late and deduction_enabled and daily_late_deduction > 0:

                    from decimal import Decimal

                    payroll_month = nigeria_date.strftime("%Y-%m")

                    # Find an existing payroll for this applicant/month.
                    cur.execute(
                        """
                        SELECT
                            id,
                            basic_salary,
                            allowance,
                            bonus,
                            deduction,
                            payment_status
                        FROM payroll
                        WHERE application_id = %s
                          AND payroll_month = %s
                        LIMIT 1
                        FOR UPDATE
                        """,
                        (applicant_id, payroll_month)
                    )

                    existing_payroll = cur.fetchone()

                    if (
                        existing_payroll
                        and str(
                            existing_payroll["payment_status"] or ""
                        ).strip().lower() != "paid"
                    ):

                        payroll_id = existing_payroll["id"]

                        # Get automatic deductions already included
                        # in this payroll.
                        cur.execute(
                            """
                            SELECT COALESCE(SUM(deduction_amount), 0)
                                AS total
                            FROM late_deductions
                            WHERE payroll_id = %s
                            """,
                            (payroll_id,)
                        )

                        previous_auto_row = cur.fetchone()

                        previous_auto = Decimal(
                            str(previous_auto_row["total"] or 0)
                        )

                        # Get every automatic deduction for this month,
                        # whether already linked or still pending.
                        cur.execute(
                            """
                            SELECT COALESCE(SUM(deduction_amount), 0)
                                AS total
                            FROM late_deductions
                            WHERE application_id = %s
                              AND attendance_date >= %s
                              AND attendance_date < (
                                  %s::date + INTERVAL '1 month'
                              )
                            """,
                            (
                                applicant_id,
                                nigeria_date.replace(day=1),
                                nigeria_date.replace(day=1)
                            )
                        )

                        month_auto_row = cur.fetchone()

                        month_auto = Decimal(
                            str(month_auto_row["total"] or 0)
                        )

                        # The payroll deduction field contains both
                        # manual and automatic deductions.
                        current_total = Decimal(
                            str(existing_payroll["deduction"] or 0)
                        )

                        manual_deduction = max(
                            Decimal("0"),
                            current_total - previous_auto
                        )

                        final_deduction = (
                            manual_deduction + month_auto
                        )

                        updated_net_salary = calculate_net_salary(
                            Decimal(str(existing_payroll["basic_salary"] or 0)),
                            Decimal(str(existing_payroll["allowance"] or 0)),
                            Decimal(str(existing_payroll["bonus"] or 0)),
                            final_deduction
                        )

                        # Update the unpaid payroll immediately.
                        cur.execute(
                            """
                            UPDATE payroll
                            SET
                                deduction = %s,
                                net_salary = %s,
                                updated_at = CURRENT_TIMESTAMP
                            WHERE id = %s
                              AND LOWER(COALESCE(payment_status, '')) <> 'paid'
                            """,
                            (
                                final_deduction,
                                updated_net_salary,
                                payroll_id
                            )
                        )

                        # Link all pending deductions for this month.
                        cur.execute(
                            """
                            UPDATE late_deductions
                            SET payroll_id = %s
                            WHERE application_id = %s
                              AND attendance_date >= %s
                              AND attendance_date < (
                                  %s::date + INTERVAL '1 month'
                              )
                              AND payroll_id IS NULL
                            """,
                            (
                                payroll_id,
                                applicant_id,
                                nigeria_date.replace(day=1),
                                nigeria_date.replace(day=1)
                            )
                        )

            # =================================================
            # COMMIT
            # =================================================

            conn.commit()

            # =================================================
            # SUCCESS
            # =================================================

            return jsonify({

                "success": True,

                "message": (
                    "Clock-in recorded successfully."
                ),

                "clock_in": (
                    nigeria_now.strftime(
                        "%I:%M %p"
                    )
                ),

                "status": attendance_status,

                "clock_in_location_verified": True,

                "distance": round(
                    distance
                ),

                "allowed_radius": radius,

                "current_time": (
                    nigeria_now.strftime(
                        "%I:%M:%S %p"
                    )
                ),

                "date": nigeria_date.strftime(
                    "%Y-%m-%d"
                ),

                "timezone": "Africa/Lagos"

            }), 200

    except Exception:

        if conn is not None:

            try:
                conn.rollback()
            except Exception:
                pass

        app.logger.exception(
            "Applicant clock-in error"
        )

        return jsonify({
            "success": False,
            "message": (
                "Unable to record clock-in. "
                "Please try again."
            )
        }), 500

    finally:

        if conn is not None:

            try:
                conn.close()
            except Exception:
                pass


# =========================================================
# APPLICANT CLOCK OUT
# =========================================================

@app.route(
    "/applicant/attendance/clock-out",
    methods=["POST"]
)
def applicant_clock_out():

    from datetime import datetime, time

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    applicant_id = session.get(
        "applicant_id"
    )

    if not applicant_id:

        return jsonify({
            "success": False,
            "message": (
                "Your applicant session has expired. "
                "Please log in again."
            )
        }), 401

    # =====================================================
    # NIGERIA TIME
    # =====================================================

    nigeria_now = get_nigeria_now()

    nigeria_date = nigeria_now.date()

    nigeria_time = nigeria_now.time()

    # =====================================================
    # GPS INPUT
    # =====================================================

    latitude_raw = (
        request.form.get(
            "latitude",
            ""
        ) or ""
    ).strip()

    longitude_raw = (
        request.form.get(
            "longitude",
            ""
        ) or ""
    ).strip()

    # =====================================================
    # CONVERT GPS
    # =====================================================

    try:

        latitude = float(
            latitude_raw
        )

        longitude = float(
            longitude_raw
        )

    except (
        ValueError,
        TypeError
    ):

        return jsonify({
            "success": False,
            "message": (
                "Unable to determine your location. "
                "Please allow location access and try again."
            )
        }), 400

    # =====================================================
    # VALIDATE GPS
    # =====================================================

    if not (-90 <= latitude <= 90):

        return jsonify({
            "success": False,
            "message": (
                "Invalid latitude received from your device."
            )
        }), 400

    if not (-180 <= longitude <= 180):

        return jsonify({
            "success": False,
            "message": (
                "Invalid longitude received from your device."
            )
        }), 400

    # =====================================================
    # DATABASE
    # =====================================================

    conn = None

    try:

        conn = get_db()

        with conn.cursor() as cur:

            # =================================================
            # GET APPLICANT
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    first_name,
                    last_name,
                    status,
                    portal_active

                FROM applications

                WHERE id = %s

                LIMIT 1
                """,
                (
                    applicant_id,
                )
            )

            applicant = cur.fetchone()

            # =================================================
            # APPLICANT NOT FOUND
            # =================================================

            if not applicant:

                return jsonify({
                    "success": False,
                    "message": "Applicant account not found."
                }), 404

            # =================================================
            # APPROVAL
            # =================================================

            applicant_status = str(
                applicant["status"] or ""
            ).strip().lower()

            if applicant_status != "approved":

                return jsonify({
                    "success": False,
                    "message": (
                        "Only approved applicants can "
                        "clock attendance."
                    )
                }), 403

            # =================================================
            # PORTAL ACTIVE
            # =================================================

            if not applicant["portal_active"]:

                return jsonify({
                    "success": False,
                    "message": (
                        "Your applicant portal has been disabled."
                    )
                }), 403

            # =================================================
            # GET SETTINGS
            # =================================================

            cur.execute(
                """
                SELECT
                    attendance_enabled,

                    company_latitude,
                    company_longitude,

                    attendance_radius,

                    clock_in_start,
                    clock_in_end,

                    clock_out_start,
                    clock_out_end,

                    late_after_minutes,
                    early_before_minutes

                FROM company_settings

                ORDER BY id ASC

                LIMIT 1
                """
            )

            settings = cur.fetchone()

            if not settings:

                return jsonify({
                    "success": False,
                    "message": (
                        "Attendance settings have not "
                        "been configured."
                    )
                }), 400

            # =================================================
            # ATTENDANCE ENABLED
            # =================================================

            if not settings["attendance_enabled"]:

                return jsonify({
                    "success": False,
                    "message": (
                        "Attendance is currently disabled "
                        "by the administrator."
                    )
                }), 403

            # =================================================
            # COMPANY LOCATION
            # =================================================

            company_latitude = (
                settings["company_latitude"]
            )

            company_longitude = (
                settings["company_longitude"]
            )

            if (
                company_latitude is None
                or company_longitude is None
            ):

                return jsonify({
                    "success": False,
                    "message": (
                        "The company attendance location "
                        "has not been configured."
                    )
                }), 400

            # =================================================
            # RADIUS
            # =================================================

            try:

                radius = int(
                    settings["attendance_radius"]
                    or 200
                )

            except (
                ValueError,
                TypeError
            ):

                radius = 200

            if radius <= 0:

                radius = 200

            # =================================================
            # CLOCK-OUT WINDOW
            # =================================================

            clock_out_start = normalize_db_time(
                settings["clock_out_start"],
                time(15, 0)
            )

            clock_out_end = normalize_db_time(
                settings["clock_out_end"],
                time(23, 0)
            )

            # =================================================
            # CHECK CLOCK-OUT WINDOW
            # =================================================

            if not is_time_in_window(
                nigeria_time,
                clock_out_start,
                clock_out_end
            ):

                return jsonify({
                    "success": False,

                    "message": (
                        "Clock-out is not currently available. "
                        f"Clock-out window is "
                        f"{clock_out_start.strftime('%I:%M %p')} "
                        f"to "
                        f"{clock_out_end.strftime('%I:%M %p')}."
                    ),

                    "current_time": (
                        nigeria_now.strftime(
                            "%I:%M:%S %p"
                        )
                    ),

                    "clock_out_start": (
                        clock_out_start.strftime(
                            "%I:%M %p"
                        )
                    ),

                    "clock_out_end": (
                        clock_out_end.strftime(
                            "%I:%M %p"
                        )
                    ),

                    "timezone": "Africa/Lagos"

                }), 403

            # =================================================
            # GET TODAY'S ATTENDANCE
            #
            # Again, use Nigeria's date rather than
            # PostgreSQL CURRENT_DATE.
            # =================================================

            cur.execute(
                """
                SELECT
                    id,
                    clock_in,
                    clock_out,
                    status

                FROM attendance

                WHERE worker_id = %s

                AND attendance_date = %s

                ORDER BY id DESC

                LIMIT 1
                """,
                (
                    applicant_id,
                    nigeria_date
                )
            )

            attendance = cur.fetchone()

            # =================================================
            # NO ATTENDANCE
            # =================================================

            if not attendance:

                return jsonify({
                    "success": False,
                    "message": (
                        "You cannot clock out because "
                        "you have not clocked in today."
                    )
                }), 400

            # =================================================
            # NO CLOCK-IN
            # =================================================

            if attendance["clock_in"] is None:

                return jsonify({
                    "success": False,
                    "message": (
                        "You cannot clock out because "
                        "you have not clocked in today."
                    )
                }), 400

            # =================================================
            # ALREADY CLOCKED OUT
            # =================================================

            if attendance["clock_out"] is not None:

                existing_clock_out = (
                    attendance["clock_out"]
                )

                if hasattr(
                    existing_clock_out,
                    "strftime"
                ):

                    formatted = (
                        existing_clock_out.strftime(
                            "%I:%M %p"
                        )
                    )

                else:

                    formatted = str(
                        existing_clock_out
                    )

                return jsonify({
                    "success": False,

                    "already_clocked_out": True,

                    "message": (
                        "You have already clocked out today."
                    ),

                    "clock_out": formatted,

                    "timezone": "Africa/Lagos"

                }), 409

            # =================================================
            # GPS DISTANCE
            # =================================================

            distance = calculate_distance_meters(
                latitude,
                longitude,
                float(company_latitude),
                float(company_longitude)
            )

            # =================================================
            # LOCATION CHECK
            # =================================================

            if distance > radius:

                return jsonify({
                    "success": False,

                    "message": (
                        "You are outside the company "
                        "attendance area. "
                        f"Distance: {round(distance)} metres. "
                        f"Allowed radius: {radius} metres."
                    ),

                    "distance": round(distance),

                    "allowed_radius": radius,

                    "timezone": "Africa/Lagos"

                }), 403

            # =================================================
            # EARLY CLOCK-OUT SETTING
            # =================================================

            try:

                early_before_minutes = int(
                    settings["early_before_minutes"]
                    or 15
                )

            except (
                ValueError,
                TypeError
            ):

                early_before_minutes = 15

            if early_before_minutes < 0:

                early_before_minutes = 15

            # =================================================
            # CALCULATE EARLY DEPARTURE
            # =================================================

            early_minutes = (
                calculate_early_clockout_minutes(
                    nigeria_time,
                    clock_out_end
                )
            )

            # =================================================
            # PRESERVE EXISTING STATUS
            #
            # This fixes an important issue in the original
            # route:
            #
            # If an applicant clocked in late, clocking out
            # should not automatically change "Late" to
            # "Present".
            # =================================================

            # =====================================================
            # PRESERVE ORIGINAL ATTENDANCE STATUS
            # =====================================================
            
            existing_status = str(
                attendance["status"] or "Present"
            ).strip().lower()
            
            if existing_status == "late":
            
                # Never change Late to Present or Early Departure.
                current_status = "Late"
            
            elif existing_status == "early departure":
            
                current_status = "Early Departure"
            
            elif early_minutes >= early_before_minutes:
            
                current_status = "Early Departure"
            
            else:
            
                current_status = "Present"
            # =================================================
            # DATABASE CLOCK-OUT TIME
            # =================================================

            db_clock_out = (
                nigeria_now.replace(
                    tzinfo=None
                )
            )

            # =================================================
            # CONVERT CLOCK-IN VALUE
            # =================================================

            clock_in_value = (
                attendance["clock_in"]
            )

            # -------------------------------------------------
            # CASE 1:
            # PostgreSQL returned datetime
            # -------------------------------------------------

            if isinstance(
                clock_in_value,
                datetime
            ):

                clock_in_naive = (
                    clock_in_value.replace(
                        tzinfo=None
                    )
                )

            # -------------------------------------------------
            # CASE 2:
            # PostgreSQL returned time
            # -------------------------------------------------

            elif isinstance(
                clock_in_value,
                time
            ):

                clock_in_naive = datetime.combine(
                    nigeria_date,
                    clock_in_value
                )

            # -------------------------------------------------
            # CASE 3:
            # PostgreSQL returned string
            # -------------------------------------------------

            else:

                clock_in_text = str(
                    clock_in_value
                ).strip()

                clock_in_naive = None

                # Try common datetime formats
                datetime_formats = [
                    "%Y-%m-%d %H:%M:%S.%f",
                    "%Y-%m-%d %H:%M:%S",
                    "%Y-%m-%d %H:%M"
                ]

                for fmt in datetime_formats:

                    try:

                        clock_in_naive = (
                            datetime.strptime(
                                clock_in_text,
                                fmt
                            )
                        )

                        break

                    except ValueError:

                        continue

                # If it was only a time
                if clock_in_naive is None:

                    time_formats = [
                        "%H:%M:%S.%f",
                        "%H:%M:%S",
                        "%H:%M"
                    ]

                    for fmt in time_formats:

                        try:

                            parsed_time = (
                                datetime.strptime(
                                    clock_in_text,
                                    fmt
                                ).time()
                            )

                            clock_in_naive = (
                                datetime.combine(
                                    nigeria_date,
                                    parsed_time
                                )
                            )

                            break

                        except ValueError:

                            continue

                # -------------------------------------------------
                # INVALID CLOCK-IN VALUE
                # -------------------------------------------------

                if clock_in_naive is None:

                    return jsonify({
                        "success": False,
                        "message": (
                            "The clock-in time could not "
                            "be processed. Please contact "
                            "the administrator."
                        )
                    }), 500

            # =================================================
            # CALCULATE TOTAL HOURS
            # =================================================

            total_seconds = (
                db_clock_out
                - clock_in_naive
            ).total_seconds()

            # =================================================
            # INVALID NEGATIVE TIME PROTECTION
            # =================================================

            if total_seconds < 0:

                return jsonify({
                    "success": False,
                    "message": (
                        "The clock-out time appears to be "
                        "earlier than the clock-in time. "
                        "Please contact the administrator."
                    )
                }), 400

            # =================================================
            # TOTAL HOURS
            # =================================================

            total_hours = (
                total_seconds / 3600
            )

            total_hours = round(
                total_hours,
                2
            )

            # =================================================
            # UPDATE ATTENDANCE
            # =================================================

            cur.execute(
                """
                UPDATE attendance

                SET
                    clock_out = %s,

                    clock_out_latitude = %s,

                    clock_out_longitude = %s,

                    clock_out_location_verified = TRUE,

                    total_hours = %s,

                    status = %s,

                    updated_at = %s

                WHERE id = %s
                """,
                (
                    db_clock_out,

                    latitude,
                    longitude,

                    total_hours,

                    current_status,

                    db_clock_out,

                    attendance["id"]
                )
            )

            # =================================================
            # VERIFY UPDATE
            # =================================================

            if cur.rowcount != 1:

                conn.rollback()

                return jsonify({
                    "success": False,
                    "message": (
                        "The attendance record could not "
                        "be updated. Please try again."
                    )
                }), 500

            # =================================================
            # COMMIT
            # =================================================

            conn.commit()

            # =================================================
            # SUCCESS
            # =================================================

            return jsonify({

                "success": True,

                "message": (
                    "Clock-out recorded successfully."
                ),

                "clock_out": (
                    nigeria_now.strftime(
                        "%I:%M %p"
                    )
                ),

                "total_hours": total_hours,

                "status": current_status,

                "clock_out_location_verified": True,

                "distance": round(
                    distance
                ),

                "allowed_radius": radius,

                "current_time": (
                    nigeria_now.strftime(
                        "%I:%M:%S %p"
                    )
                ),

                "date": nigeria_date.strftime(
                    "%Y-%m-%d"
                ),

                "timezone": "Africa/Lagos"

            }), 200

    except Exception:

        if conn is not None:

            try:
                conn.rollback()
            except Exception:
                pass

        app.logger.exception(
            "Applicant clock-out error"
        )

        return jsonify({
            "success": False,
            "message": (
                "Unable to record clock-out. "
                "Please try again."
            )
        }), 500

    finally:

        if conn is not None:

            try:
                conn.close()
            except Exception:
                pass
# ============================================================
# APPLICANT ATTENDANCE HISTORY
# ============================================================

@app.route("/applicant/attendance/history")
def applicant_attendance_history():

    applicant_id = session.get(
        "applicant_id"
    )

    if not applicant_id:

        return redirect(
            url_for("applicant_login")
        )


    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    attendance_date,
                    clock_in,
                    clock_out,
                    total_hours,
                    status,
                    clock_in_location_verified,
                    clock_out_location_verified

                FROM attendance

                WHERE worker_id = %s

                ORDER BY attendance_date DESC

                """,
                (applicant_id,)
            )

            attendance_history = cur.fetchall()


    finally:

        conn.close()


    return render_template(
        "applicant_attendance_history.html",

        attendance_history=attendance_history
    )

# =========================================================
# CHECK WHETHER A TIME IS WITHIN AN ATTENDANCE WINDOW
# =========================================================

def is_time_in_window(current_time, start_time, end_time):
    """
    Return True when current_time falls within the
    configured attendance window.

    Supports normal windows such as:
        06:00 AM - 10:00 AM

    Also supports windows that cross midnight, such as:
        10:00 PM - 02:00 AM
    """

    if current_time is None:
        return False

    if start_time is None or end_time is None:
        return False

    # -----------------------------------------------------
    # NORMAL SAME-DAY WINDOW
    # Example: 06:00 -> 10:00
    # -----------------------------------------------------

    if start_time <= end_time:

        return (
            start_time
            <= current_time
            <= end_time
        )

    # -----------------------------------------------------
    # OVERNIGHT WINDOW
    # Example: 22:00 -> 02:00
    # -----------------------------------------------------

    return (
        current_time >= start_time
        or
        current_time <= end_time
    )

# =========================================================
# CALCULATE CLOCK-IN LATENESS
# =========================================================

def calculate_lateness_minutes(
    current_time,
    scheduled_start
):
    """
    Calculate how many minutes the user is late
    compared with the configured clock-in start time.

    Example:
        Scheduled: 08:00 AM
        Actual:    08:15 AM
        Result:    15 minutes
    """

    if current_time is None:
        return 0

    if scheduled_start is None:
        return 0

    try:

        current_minutes = (
            current_time.hour * 60
            + current_time.minute
        )

        scheduled_minutes = (
            scheduled_start.hour * 60
            + scheduled_start.minute
        )

        lateness = (
            current_minutes
            - scheduled_minutes
        )

        # Never return a negative lateness.
        return max(
            0,
            lateness
        )

    except Exception:

        app.logger.exception(
            "Unable to calculate attendance lateness."
        )

        return 0

# =========================================================
# CALCULATE EARLY CLOCK-OUT MINUTES
# =========================================================

def calculate_early_clockout_minutes(
    current_time,
    scheduled_end
):
    """
    Calculate how many minutes early a worker clocks out
    compared with the configured clock-out end time.

    Example:
        Scheduled end: 05:00 PM
        Actual clock-out: 04:30 PM
        Result: 30 minutes early
    """

    if current_time is None:
        return 0

    if scheduled_end is None:
        return 0

    try:

        current_minutes = (
            current_time.hour * 60
            + current_time.minute
        )

        scheduled_end_minutes = (
            scheduled_end.hour * 60
            + scheduled_end.minute
        )

        early_minutes = (
            scheduled_end_minutes
            - current_minutes
        )

        # If the person clocks out after the scheduled
        # end time, they are not early.
        return max(
            0,
            early_minutes
        )

    except Exception:

        app.logger.exception(
            "Unable to calculate early clock-out minutes."
        )

        return 0

# ============================================================
# PAYROLL ROUTES
# PostgreSQL VERSION
# ============================================================

from decimal import Decimal, InvalidOperation
from datetime import datetime
from flask import (
    request,
    render_template,
    redirect,
    url_for,
    flash,
    session,
    send_file
)

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

import os
import tempfile


# ============================================================
# HELPER: CONVERT MONEY SAFELY
# ============================================================

def payroll_decimal(value):
    """
    Safely convert form values to Decimal.
    Prevents invalid or empty salary values from crashing the app.
    """

    try:

        if value is None:
            return Decimal("0.00")

        value = str(value).strip()

        if not value:
            return Decimal("0.00")

        # Remove commas if user enters 150,000
        value = value.replace(",", "")

        amount = Decimal(value)

        if amount < 0:
            raise ValueError("Amount cannot be negative.")

        return amount.quantize(
            Decimal("0.01")
        )

    except (InvalidOperation, ValueError):

        raise ValueError(
            "Please enter valid salary amounts."
        )


# ============================================================
# HELPER: CALCULATE NET SALARY
# ============================================================

def calculate_net_salary(
    basic_salary,
    allowance,
    bonus,
    deduction
):

    return (
        basic_salary
        + allowance
        + bonus
        - deduction
    ).quantize(
        Decimal("0.01")
    )

from functools import wraps


def require_admin(view_function):

    @wraps(view_function)
    def decorated_view(*args, **kwargs):

        if not session.get("admin_id"):

            flash(
                "You must be logged in as an administrator to access this page.",
                "error"
            )

            return redirect(
                url_for("admin_login")
            )

        return view_function(*args, **kwargs)

    return decorated_view
# ============================================================
# ADMIN PAYROLL DASHBOARD
# ============================================================
# ============================================================
# ADMIN PAYROLL
# ============================================================
@app.route("/admin/payroll")
@require_admin
def admin_payroll():

    conn = None

    try:
        conn = get_db()

        with conn.cursor() as cur:

            # =====================================================
            # PAYROLL RECORDS
            # =====================================================
            cur.execute(
                """
                SELECT
                    p.id,
                    p.application_id,
                    p.payroll_month,
                    p.basic_salary,
                    p.allowance,
                    p.bonus,
                    p.deduction,
                    p.net_salary,
                    p.payment_status,
                    p.paid_at,
                    p.created_at,
                    p.updated_at,

                    a.application_number,
                    a.first_name,
                    a.middle_name,
                    a.last_name,
                    a.position_applied,
                    a.status AS application_status

                FROM payroll p

                INNER JOIN applications a
                    ON a.id = p.application_id

                ORDER BY
                    p.created_at DESC,
                    p.id DESC
                """
            )

            payrolls = cur.fetchall()

            # =====================================================
            # TOTAL PAYROLL RECORDS
            # =====================================================
            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM payroll
                """
            )

            total_payroll = cur.fetchone()["total"]

            # =====================================================
            # PAID PAYROLL COUNT
            # =====================================================
            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM payroll
                WHERE payment_status = 'Paid'
                """
            )

            paid_payroll = cur.fetchone()["total"]

            # =====================================================
            # PENDING PAYROLL COUNT
            # =====================================================
            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM payroll
                WHERE payment_status = 'Pending'
                """
            )

            pending_payroll = cur.fetchone()["total"]

            # =====================================================
            # TOTAL SALARY
            # =====================================================
            cur.execute(
                """
                SELECT
                    COALESCE(
                        SUM(net_salary),
                        0
                    ) AS total_salary

                FROM payroll
                """
            )

            total_salary = cur.fetchone()["total_salary"]

            # =====================================================
            # TOTAL AMOUNT PAID
            # =====================================================
            cur.execute(
                """
                SELECT
                    COALESCE(
                        SUM(net_salary),
                        0
                    ) AS total_paid

                FROM payroll

                WHERE payment_status = 'Paid'
                """
            )

            total_paid = cur.fetchone()["total_paid"]

            # =====================================================
            # TOTAL AMOUNT PENDING
            # =====================================================
            cur.execute(
                """
                SELECT
                    COALESCE(
                        SUM(net_salary),
                        0
                    ) AS total_pending

                FROM payroll

                WHERE payment_status = 'Pending'
                """
            )

            total_pending = cur.fetchone()["total_pending"]

        # =========================================================
        # RENDER ADMIN PAYROLL
        # =========================================================
        return render_template(
            "admin_payroll.html",

            payrolls=payrolls,

            total_payroll=total_payroll,

            paid_payroll=paid_payroll,

            pending_payroll=pending_payroll,

            total_salary=total_salary,

            total_paid=total_paid,

            total_pending=total_pending
        )

    except Exception as e:

        if conn:
            conn.rollback()

        app.logger.exception(
            "Error loading admin payroll."
        )

        flash(
            "Unable to load payroll information at the moment.",
            "danger"
        )

        return redirect(
            url_for("admin_dashboard")
        )

    finally:

        if conn:
            conn.close()
# ============================================================
# CREATE PAYROLL
# ============================================================
# ============================================================
# CREATE PAYROLL
# ============================================================
@app.route(
    "/admin/payroll/create",
    methods=["GET", "POST"]
)
@require_admin
def create_payroll():

    conn = None

    try:
        conn = get_db()

        # =====================================================
        # CREATE PAYROLL
        # =====================================================

        if request.method == "POST":

            try:

                application_id_raw = request.form.get(
                    "application_id",
                    ""
                ).strip()

                if not application_id_raw:
                    raise ValueError(
                        "Please select an approved applicant."
                    )

                try:
                    application_id = int(
                        application_id_raw
                    )
                except ValueError:
                    raise ValueError(
                        "Invalid applicant selected."
                    )

                payroll_month = request.form.get(
                    "payroll_month",
                    ""
                ).strip()

                if not payroll_month:
                    raise ValueError(
                        "Please select a payroll month."
                    )

                # =================================================
                # SALARY VALUES
                # =================================================

                basic_salary = payroll_decimal(
                    request.form.get(
                        "basic_salary",
                        "0"
                    )
                )

                allowance = payroll_decimal(
                    request.form.get(
                        "allowance",
                        "0"
                    )
                )

                bonus = payroll_decimal(
                    request.form.get(
                        "bonus",
                        "0"
                    )
                )
                other_deduction = payroll_decimal(
                    request.form.get(
                        "other_deduction",
                        "0"
                    )
                )
                
                other_deduction_reason = request.form.get(
                    "other_deduction_reason",
                    ""
                ).strip()
                
                if other_deduction < 0:
                    raise ValueError(
                        "Other deduction cannot be negative."
                    )
                
                if other_deduction > 0 and not other_deduction_reason:
                    raise ValueError(
                        "Please provide the reason for the other deduction."
                    )
                # =================================================
                # CALCULATE NET SALARY
                # =================================================

                
                with conn.cursor() as cur:

                    # =============================================
                    # GET APPLICANT
                    # =============================================

                    cur.execute(
                        """
                        SELECT
                            id,
                            application_number,
                            first_name,
                            middle_name,
                            last_name,
                            position_applied,
                            status
                        FROM applications
                        WHERE id = %s
                        LIMIT 1
                        """,
                        (application_id,)
                    )

                    applicant = cur.fetchone()

                    if not applicant:
                        raise ValueError(
                            "Applicant was not found."
                        )

                    # =============================================
                    # APPROVED ONLY
                    # =============================================

                    applicant_status = (
                        applicant["status"] or ""
                    ).strip().lower()

                    if applicant_status != "approved":
                        raise ValueError(
                            "Payroll can only be created for an approved applicant."
                        )

                    # =============================================
                    # DUPLICATE CHECK
                    # =============================================

                    cur.execute(
                        """
                        SELECT id
                        FROM payroll
                        WHERE application_id = %s
                          AND payroll_month = %s
                        LIMIT 1
                        """,
                        (
                            application_id,
                            payroll_month
                        )
                    )

                    existing = cur.fetchone()

                    if existing:
                        raise ValueError(
                            "Payroll for this applicant and month already exists."
                        )

                    # =============================================
                    # RECOVER MISSING AUTOMATIC LATE DEDUCTIONS
                    # =============================================
                    

                    # =============================================
                    # SELECT ATTENDANCE DEDUCTION PERIOD
                    # =============================================

                    from decimal import Decimal
                    from datetime import datetime, time, timedelta

                    attendance_period_start_raw = request.form.get(
                        "attendance_period_start", ""
                    ).strip()

                    attendance_period_end_raw = request.form.get(
                        "attendance_period_end", ""
                    ).strip()

                    if not attendance_period_start_raw or not attendance_period_end_raw:
                        raise ValueError(
                            "Please select both attendance period dates."
                        )

                    try:
                        attendance_period_start = datetime.strptime(
                            attendance_period_start_raw, "%Y-%m-%d"
                        ).date()

                        attendance_period_end = datetime.strptime(
                            attendance_period_end_raw, "%Y-%m-%d"
                        ).date()

                    except ValueError:
                        raise ValueError(
                            "Invalid attendance period. Please select valid dates."
                        )

                    if attendance_period_start > attendance_period_end:
                        raise ValueError(
                            "The attendance period start date cannot be after the end date."
                        )

                    # =============================================
                    # GET WORKER'S AUTOMATIC DEDUCTION SETTINGS
                    # =============================================

                    cur.execute(
                        """
                        SELECT
                            work_resumption_time,
                            work_grace_minutes,
                            late_deduction_amount,
                            late_deduction_enabled
                        FROM applications
                        WHERE id = %s
                        LIMIT 1
                        """,
                        (application_id,)
                    )

                    worker_settings = cur.fetchone()

                    if not worker_settings:
                        raise ValueError(
                            "Unable to load the worker's attendance settings."
                        )

                    automatic_enabled = bool(
                        worker_settings["late_deduction_enabled"]
                    )

                    daily_deduction = Decimal(
                        str(worker_settings["late_deduction_amount"] or 0)
                    )

                    # =============================================
                    # RECOVER LATE ATTENDANCE WITHIN SELECTED DATES
                    # =============================================

                    if automatic_enabled and daily_deduction > 0:

                        scheduled_time = normalize_db_time(
                            worker_settings["work_resumption_time"],
                            time(8, 0)
                        )

                        try:
                            grace_minutes = int(
                                worker_settings["work_grace_minutes"]
                                if worker_settings["work_grace_minutes"] is not None
                                else 15
                            )
                        except (TypeError, ValueError):
                            grace_minutes = 15

                        grace_minutes = max(
                            0,
                            min(grace_minutes, 240)
                        )

                        cur.execute(
                            """
                            SELECT
                                attendance_date,
                                clock_in,
                                status
                            FROM attendance
                            WHERE worker_id = %s
                              AND attendance_date >= %s
                              AND attendance_date <= %s
                              AND clock_in IS NOT NULL
                            ORDER BY attendance_date ASC
                            """,
                            (
                                application_id,
                                attendance_period_start,
                                attendance_period_end
                            )
                        )

                        attendance_rows = cur.fetchall()

                        for attendance_row in attendance_rows:

                            actual_clock_in = attendance_row["clock_in"]

                            if isinstance(actual_clock_in, str):
                                try:
                                    actual_clock_in = datetime.fromisoformat(
                                        actual_clock_in
                                    )
                                except ValueError:
                                    continue

                            if not isinstance(actual_clock_in, datetime):
                                continue

                            attendance_date = attendance_row["attendance_date"]

                            if isinstance(attendance_date, datetime):
                                attendance_date = attendance_date.date()

                            allowed_datetime = (
                                datetime.combine(
                                    attendance_date,
                                    scheduled_time
                                )
                                + timedelta(minutes=grace_minutes)
                            )

                            is_late = (
                                actual_clock_in > allowed_datetime
                                or str(
                                    attendance_row["status"] or ""
                                ).strip().lower() == "late"
                            )

                            if not is_late:
                                continue

                            seconds_late = (
                                actual_clock_in - allowed_datetime
                            ).total_seconds()

                            minutes_late = max(
                                0,
                                int(seconds_late // 60)
                            )

                            cur.execute(
                                """
                                INSERT INTO late_deductions (
                                    application_id,
                                    attendance_date,
                                    scheduled_time,
                                    grace_minutes,
                                    allowed_arrival_time,
                                    actual_clock_in,
                                    minutes_late,
                                    deduction_amount
                                )
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

                                ON CONFLICT (application_id, attendance_date)
                                DO UPDATE SET
                                    scheduled_time = EXCLUDED.scheduled_time,
                                    grace_minutes = EXCLUDED.grace_minutes,
                                    allowed_arrival_time = EXCLUDED.allowed_arrival_time,
                                    actual_clock_in = EXCLUDED.actual_clock_in,
                                    minutes_late = EXCLUDED.minutes_late,
                                    deduction_amount = EXCLUDED.deduction_amount

                                WHERE late_deductions.payroll_id IS NULL
                                """,
                                (
                                    application_id,
                                    attendance_date,
                                    scheduled_time,
                                    grace_minutes,
                                    allowed_datetime.time(),
                                    actual_clock_in,
                                    minutes_late,
                                    daily_deduction
                                )
                            )

                    # =============================================
                    # TOTAL LATE DEDUCTION FOR SELECTED DATE RANGE
                    # =============================================

                    cur.execute(
                        """
                        SELECT COALESCE(
                            SUM(deduction_amount), 0
                        ) AS total_late_deductions
                        FROM late_deductions
                        WHERE application_id = %s
                          AND attendance_date >= %s
                          AND attendance_date <= %s
                          AND payroll_id IS NULL
                        """,
                        (
                            application_id,
                            attendance_period_start,
                            attendance_period_end
                        )
                    )

                    late_deduction_row = cur.fetchone()

                    automatic_late_deduction = Decimal(
                        str(
                            late_deduction_row["total_late_deductions"] or 0
                        )
                    )

                    # =============================================
                    # COMBINE MANUAL AND AUTOMATIC DEDUCTIONS
                    # =============================================
                    deduction = (
                        other_deduction
                        + automatic_late_deduction
                    )

                    net_salary = calculate_net_salary(
                        basic_salary,
                        allowance,
                        bonus,
                        deduction
                    )

                    if net_salary < 0:
                        raise ValueError(
                            "Total deductions exceed the worker's earnings."
                        )

                    # =============================================
                    # INSERT PAYROLL WITH ATTENDANCE DATE RANGE
                    # =============================================


                    # =============================================
                    # INSERT PAYROLL ONCE WITH ATTENDANCE PERIOD
                    # =============================================

                    cur.execute(
                        """
                        INSERT INTO payroll (
                            application_id,
                            payroll_month,
                            attendance_period_start,
                            attendance_period_end,
                            basic_salary,
                            allowance,
                            bonus,
                            deduction,
                            other_deduction,
                            other_deduction_reason,
                            net_salary,
                            payment_status,
                            created_at,
                            updated_at
                        )
                        VALUES (
                            %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, 'Pending',
                            CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
                        )
                        RETURNING id
                        """,
                        (
                            application_id,
                            payroll_month,
                            attendance_period_start,
                            attendance_period_end,
                            basic_salary,
                            allowance,
                            bonus,
                            deduction,
                            other_deduction,
                            other_deduction_reason or None,
                            net_salary
                        )
                    )

                    payroll_row = cur.fetchone()

                    if not payroll_row:
                        raise ValueError(
                            "Payroll could not be created."
                        )

                    # =============================================
                    # LINK LATE DEDUCTIONS TO THIS PAYROLL
                    # USING THE SELECTED ATTENDANCE PERIOD
                    # =============================================

                    cur.execute(
                        """
                        UPDATE late_deductions
                        SET payroll_id = %s
                        WHERE application_id = %s
                          AND attendance_date >= %s
                          AND attendance_date <= %s
                          AND payroll_id IS NULL
                        """,
                        (
                            payroll_row["id"],
                            application_id,
                            attendance_period_start,
                            attendance_period_end
                        )
                    )


                conn.commit()

                flash(
                    "Payroll created successfully.",
                    "success"
                )

                return redirect(
                    url_for("admin_payroll")
                )

            except ValueError as e:

                conn.rollback()

                flash(
                    str(e),
                    "error"
                )

        # =====================================================
        # LOAD APPROVED APPLICANTS
        # =====================================================

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    position_applied,
                    status
                FROM applications
                WHERE TRIM(LOWER(status)) = 'approved'
                ORDER BY
                    first_name ASC,
                    last_name ASC
                """
            )

            approved_applicants = cur.fetchall()

        # =====================================================
        # RENDER PAGE
        # =====================================================

        return render_template(
            "create_payroll.html",
            approved_applicants=approved_applicants
        )

    except Exception:

        if conn:
            conn.rollback()

        app.logger.exception(
            "Error creating/loading payroll."
        )

        flash(
            "An error occurred while loading the payroll page.",
            "error"
        )

        return redirect(
            url_for("admin_payroll")
        )

    finally:

        if conn:
            conn.close()

# ============================================================
# EDIT PAYROLL
# ============================================================
@app.route(
    "/admin/payroll/<int:payroll_id>/edit",
    methods=["GET", "POST"]
)
@require_admin
def edit_payroll(payroll_id):

    conn = None
    payroll = None

    try:
        conn = get_db()

        with conn.cursor() as cur:

            # =================================================
            # GET EXISTING PAYROLL
            # =================================================

            cur.execute(
                """
                SELECT
                    p.id,
                    p.application_id,
                    p.payroll_month,
                    p.attendance_period_start,
                    p.attendance_period_end,
                    p.other_deduction_reason,
                    p.basic_salary,
                    p.allowance,
                    p.bonus,
                    p.deduction,
                    p.net_salary,
                    p.payment_status,
                    p.paid_at,
                    p.created_at,
                    p.updated_at,

                    a.first_name,
                    a.middle_name,
                    a.last_name,
                    a.application_number,
                    a.position_applied,
                    a.status AS application_status

                FROM payroll p

                INNER JOIN applications a
                    ON a.id = p.application_id

                WHERE p.id = %s

                LIMIT 1
                """,
                (payroll_id,)
            )

            payroll = cur.fetchone()

            # =================================================
            # PAYROLL NOT FOUND
            # =================================================

            if not payroll:

                flash(
                    "Payroll record not found.",
                    "error"
                )

                return redirect(
                    url_for("admin_payroll")
                )

            # =================================================
            # ONLY APPROVED APPLICANTS
            # =================================================

            application_status = str(
                payroll["application_status"] or ""
            ).strip().lower()

            if application_status != "approved":

                flash(
                    "Payroll can only be edited for approved applicants.",
                    "error"
                )

                return redirect(
                    url_for("admin_payroll")
                )

            # =================================================
            # PROCESS FORM
            # =================================================

            if request.method == "POST":

                try:

                    # =========================================
                    # PAYROLL MONTH
                    # =========================================

                    payroll_month = request.form.get(
                        "payroll_month",
                        ""
                    ).strip()

                    if not payroll_month:

                        raise ValueError(
                            "Please select a payroll month."
                        )

                    # =========================================
                    # SALARY VALUES
                    # =========================================

                    basic_salary = payroll_decimal(
                        request.form.get(
                            "basic_salary",
                            "0"
                        )
                    )

                    allowance = payroll_decimal(
                        request.form.get(
                            "allowance",
                            "0"
                        )
                    )

                    bonus = payroll_decimal(
                        request.form.get(
                            "bonus",
                            "0"
                        )
                    )

                    deduction = payroll_decimal(
                        request.form.get(
                            "deduction",
                            "0"
                        )
                    )

                    # =========================================
                    # PREVENT NEGATIVE VALUES
                    # =========================================

                    if basic_salary < 0:
                        raise ValueError(
                            "Basic salary cannot be negative."
                        )

                    if allowance < 0:
                        raise ValueError(
                            "Allowance cannot be negative."
                        )

                    if bonus < 0:
                        raise ValueError(
                            "Bonus cannot be negative."
                        )

                    if deduction < 0:
                        raise ValueError(
                            "Deduction cannot be negative."
                        )

                    # =========================================
                    # CALCULATE NET SALARY
                    # =========================================

                    # =========================================
                    # PRESERVE AUTOMATIC LATE DEDUCTIONS
                    # =========================================

                    # =========================================
                    # ATTENDANCE DATE RANGE
                    # =========================================

                    from decimal import Decimal
                    from datetime import datetime

                    start_raw = request.form.get(
                        "attendance_period_start", ""
                    ).strip()

                    end_raw = request.form.get(
                        "attendance_period_end", ""
                    ).strip()

                    if not start_raw or not end_raw:
                        raise ValueError(
                            "Please select both attendance period dates."
                        )

                    try:
                        attendance_period_start = datetime.strptime(
                            start_raw, "%Y-%m-%d"
                        ).date()

                        attendance_period_end = datetime.strptime(
                            end_raw, "%Y-%m-%d"
                        ).date()

                    except ValueError:
                        raise ValueError(
                            "Please enter valid attendance period dates."
                        )

                    if attendance_period_start > attendance_period_end:
                        raise ValueError(
                            "The attendance start date cannot be after the end date."
                        )

                    # =========================================
                    # CHECK WHETHER PAYROLL IS ALREADY PAID
                    # =========================================

                    is_paid = (
                        str(payroll["payment_status"] or "")
                        .strip()
                        .lower() == "paid"
                    )
                    # =========================================
                    # PROTECT ALREADY-PAID PAYROLL
                    # =========================================

                    if is_paid:
                        raise ValueError(
                            "This payroll has already been paid. "
                            "Paid payroll records cannot be edited."
                        )
                    # =========================================
                    # GET AUTOMATIC DEDUCTIONS ALREADY LINKED
                    # TO THIS PAYROLL
                    # =========================================

                    cur.execute(
                        """
                        SELECT
                            COALESCE(SUM(deduction_amount), 0) AS total
                        FROM late_deductions
                        WHERE payroll_id = %s
                        """,
                        (payroll_id,)
                    )

                    linked_row = cur.fetchone()

                    linked_auto = Decimal(
                        str(linked_row["total"] or 0)
                    )

                    # The submitted deduction contains both manual
                    # and automatic deductions. Recover the manual part.
                    manual_deduction = (
                        Decimal(str(deduction or 0)) - linked_auto
                    )

                    if manual_deduction < 0:
                        manual_deduction = Decimal("0")

                    # =========================================
                    # HANDLE PAID PAYROLL
                    # =========================================

                    if is_paid:

                        old_start = payroll["attendance_period_start"]
                        old_end = payroll["attendance_period_end"]

                        if isinstance(old_start, datetime):
                            old_start = old_start.date()

                        if isinstance(old_end, datetime):
                            old_end = old_end.date()

                        if (
                            attendance_period_start != old_start
                            or attendance_period_end != old_end
                        ):
                            raise ValueError(
                                "The attendance period of an already-paid "
                                "payroll cannot be changed."
                            )

                        automatic_total = linked_auto

                    else:

                        # =====================================
                        # RELEASE OLD DEDUCTIONS LINKED TO THIS
                        # UNPAID PAYROLL
                        # =====================================

                        # Remove this payroll's old deductions
                        # within the newly selected attendance period.
                        # They will be recalculated from attendance.

                        cur.execute(
                            """
                            DELETE FROM late_deductions
                            WHERE application_id = %s
                              AND attendance_date >= %s
                              AND attendance_date <= %s
                              AND payroll_id = %s
                            """,
                            (
                                payroll["application_id"],
                                attendance_period_start,
                                attendance_period_end,
                                payroll_id
                            )
                        )

                        cur.execute(
                            """
                            UPDATE late_deductions
                            SET payroll_id = NULL
                            WHERE payroll_id = %s
                            """,
                            (payroll_id,)
                        )

                        # =============================================
                        # LOAD WORKER'S AUTOMATIC DEDUCTION SETTINGS
                        # =============================================

                        cur.execute(
                            """
                            SELECT
                                work_resumption_time,
                                work_grace_minutes,
                                late_deduction_amount,
                                late_deduction_enabled
                            FROM applications
                            WHERE id = %s
                            LIMIT 1
                            """,
                            (payroll["application_id"],)
                        )

                        worker_settings = cur.fetchone()

                        if not worker_settings:
                            raise ValueError(
                                "Unable to load the worker's attendance settings."
                            )

                        automatic_enabled = bool(
                            worker_settings["late_deduction_enabled"]
                        )

                        daily_deduction = Decimal(
                            str(
                                worker_settings["late_deduction_amount"] or 0
                            )
                        )

                        # =============================================
                        # RECOVER LATE ATTENDANCE IN SELECTED DATE RANGE
                        # =============================================

                        if automatic_enabled and daily_deduction > 0:

                            scheduled_time = normalize_db_time(
                                worker_settings["work_resumption_time"],
                                time(8, 0)
                            )

                            try:
                                grace_minutes = int(
                                    worker_settings["work_grace_minutes"]
                                    if worker_settings["work_grace_minutes"] is not None
                                    else 15
                                )
                            except (TypeError, ValueError):
                                grace_minutes = 15

                            grace_minutes = max(
                                0,
                                min(grace_minutes, 240)
                            )

                            cur.execute(
                                """
                                SELECT
                                    attendance_date,
                                    clock_in,
                                    status
                                FROM attendance
                                WHERE worker_id = %s
                                  AND attendance_date >= %s
                                  AND attendance_date <= %s
                                  AND clock_in IS NOT NULL
                                ORDER BY attendance_date ASC
                                """,
                                (
                                    payroll["application_id"],
                                    attendance_period_start,
                                    attendance_period_end
                                )
                            )

                            attendance_rows = cur.fetchall()

                            for attendance_row in attendance_rows:

                                actual_clock_in = attendance_row["clock_in"]

                                if isinstance(actual_clock_in, str):
                                    try:
                                        actual_clock_in = datetime.fromisoformat(
                                            actual_clock_in
                                        )
                                    except ValueError:
                                        continue

                                if not isinstance(actual_clock_in, datetime):
                                    continue

                                attendance_date = attendance_row["attendance_date"]

                                if isinstance(attendance_date, datetime):
                                    attendance_date = attendance_date.date()

                                allowed_datetime = (
                                    datetime.combine(
                                        attendance_date,
                                        scheduled_time
                                    )
                                    + timedelta(minutes=grace_minutes)
                                )

                                is_late = (
                                    actual_clock_in > allowed_datetime
                                    or str(
                                        attendance_row["status"] or ""
                                    ).strip().lower() == "late"
                                )

                                if not is_late:
                                    continue

                                seconds_late = (
                                    actual_clock_in - allowed_datetime
                                ).total_seconds()

                                minutes_late = max(
                                    0,
                                    int(seconds_late // 60)
                                )

                                cur.execute(
                                    """
                                    INSERT INTO late_deductions (
                                        application_id,
                                        attendance_date,
                                        scheduled_time,
                                        grace_minutes,
                                        allowed_arrival_time,
                                        actual_clock_in,
                                        minutes_late,
                                        deduction_amount
                                    )
                                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

                                    ON CONFLICT (
                                        application_id,
                                        attendance_date
                                    )
                                    DO UPDATE SET
                                        scheduled_time = EXCLUDED.scheduled_time,
                                        grace_minutes = EXCLUDED.grace_minutes,
                                        allowed_arrival_time = EXCLUDED.allowed_arrival_time,
                                        actual_clock_in = EXCLUDED.actual_clock_in,
                                        minutes_late = EXCLUDED.minutes_late,
                                        deduction_amount = EXCLUDED.deduction_amount

                                    WHERE late_deductions.payroll_id IS NULL
                                    """,
                                    (
                                        payroll["application_id"],
                                        attendance_date,
                                        scheduled_time,
                                        grace_minutes,
                                        allowed_datetime.time(),
                                        actual_clock_in,
                                        minutes_late,
                                        daily_deduction
                                    )
                                )

                        # =====================================
                        # GET AUTOMATIC DEDUCTIONS FOR THE NEW
                        # SELECTED ATTENDANCE DATE RANGE
                        # =====================================

                        cur.execute(
                            """
                            SELECT
                                COALESCE(SUM(deduction_amount), 0) AS total
                            FROM late_deductions
                            WHERE application_id = %s
                              AND attendance_date >= %s
                              AND attendance_date <= %s
                              AND payroll_id IS NULL
                            """,
                            (
                                payroll["application_id"],
                                attendance_period_start,
                                attendance_period_end
                            )
                        )

                        automatic_row = cur.fetchone()

                        automatic_total = Decimal(
                            str(automatic_row["total"] or 0)
                        )

                    # =========================================
                    # COMBINE MANUAL AND AUTOMATIC DEDUCTIONS
                    # =========================================

                    deduction = (
                        manual_deduction + automatic_total
                    )

                    # =========================================
                    # RECALCULATE NET SALARY
                    # =========================================

                    net_salary = calculate_net_salary(
                        basic_salary,
                        allowance,
                        bonus,
                        deduction
                    )

                    if net_salary < 0:
                        raise ValueError(
                            "Deduction cannot be greater than "
                            "total earnings."
                        )

                    

                    # =========================================
                    # CHECK DUPLICATE MONTH
                    # =========================================

                    cur.execute(
                        """
                        SELECT id
                        FROM payroll

                        WHERE application_id = %s
                          AND payroll_month = %s
                          AND id != %s

                        LIMIT 1
                        """,
                        (
                            payroll["application_id"],
                            payroll_month,
                            payroll_id
                        )
                    )

                    duplicate = cur.fetchone()

                    if duplicate:

                        raise ValueError(
                            "Another payroll record already exists "
                            "for this applicant and month."
                        )

                    # =========================================
                    # UPDATE PAYROLL
                    # =========================================

                    cur.execute(
                        """
                        UPDATE payroll
                        SET
                            payroll_month = %s,
                            attendance_period_start = %s,
                            attendance_period_end = %s,
                            basic_salary = %s,
                            allowance = %s,
                            bonus = %s,
                            deduction = %s,
                            other_deduction = %s,
                            net_salary = %s,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE id = %s
                        """,
                        (
                            payroll_month,
                            attendance_period_start,
                            attendance_period_end,
                            basic_salary,
                            allowance,
                            bonus,
                            deduction,
                            manual_deduction,
                            net_salary,
                            payroll_id
                        )
                    )

                    # =========================================
                    # VERIFY PAYROLL UPDATE
                    # =========================================

                    if cur.rowcount != 1:
                        raise ValueError(
                            "Payroll record could not be updated."
                        )
                    # =========================================
                    # LINK PENDING AUTOMATIC DEDUCTIONS
                    # =========================================

                    # =========================================
                    # LINK AUTOMATIC DEDUCTIONS USING THE
                    # SELECTED ATTENDANCE DATE RANGE
                    # =========================================

                    if not is_paid:
                        cur.execute(
                            """
                            UPDATE late_deductions
                            SET payroll_id = %s
                            WHERE application_id = %s
                              AND attendance_date >= %s
                              AND attendance_date <= %s
                              AND payroll_id IS NULL
                            """,
                            (
                                payroll_id,
                                payroll["application_id"],
                                attendance_period_start,
                                attendance_period_end
                            )
                        )
                    
                    # =========================================
                    # COMMIT
                    # =========================================

                    conn.commit()

                    flash(
                        "Payroll updated successfully.",
                        "success"
                    )

                    return redirect(
                        url_for("admin_payroll")
                    )

                except ValueError as e:

                    conn.rollback()

                    flash(
                        str(e),
                        "error"
                    )

                    # -----------------------------------------
                    # KEEP USER'S SUBMITTED VALUES
                    # -----------------------------------------

                    payroll = dict(payroll)

                    payroll["payroll_month"] = (
                        request.form.get(
                            "payroll_month",
                            payroll["payroll_month"]
                        )
                    )

                    payroll["basic_salary"] = (
                        request.form.get(
                            "basic_salary",
                            payroll["basic_salary"]
                        )
                    )

                    payroll["allowance"] = (
                        request.form.get(
                            "allowance",
                            payroll["allowance"]
                        )
                    )

                    payroll["bonus"] = (
                        request.form.get(
                            "bonus",
                            payroll["bonus"]
                        )
                    )

                    payroll["deduction"] = (
                        request.form.get(
                            "deduction",
                            payroll["deduction"]
                        )
                    )

                except Exception:

                    conn.rollback()

                    app.logger.exception(
                        "Error updating payroll %s.",
                        payroll_id
                    )

                    flash(
                        "Unable to update payroll. "
                        "Please check the information and try again.",
                        "error"
                    )

                    payroll = dict(payroll)

                    payroll["payroll_month"] = (
                        request.form.get(
                            "payroll_month",
                            payroll["payroll_month"]
                        )
                    )

                    payroll["basic_salary"] = (
                        request.form.get(
                            "basic_salary",
                            payroll["basic_salary"]
                        )
                    )

                    payroll["allowance"] = (
                        request.form.get(
                            "allowance",
                            payroll["allowance"]
                        )
                    )

                    payroll["bonus"] = (
                        request.form.get(
                            "bonus",
                            payroll["bonus"]
                        )
                    )

                    payroll["deduction"] = (
                        request.form.get(
                            "deduction",
                            payroll["deduction"]
                        )
                    )

    except Exception:

        if conn:
            conn.rollback()

        app.logger.exception(
            "Error loading edit payroll page %s.",
            payroll_id
        )

        flash(
            "Unable to load the payroll record.",
            "error"
        )

        return redirect(
            url_for("admin_payroll")
        )

    finally:

        if conn:
            conn.close()

    # =========================================================
    # SHOW EDIT PAGE
    # =========================================================

    return render_template(
        "edit_payroll.html",
        payroll=payroll
    )

# ============================================================
# MARK PAYROLL AS PAID
# ============================================================

# ============================================================
# MARK PAYROLL AS PAID
# ============================================================
@app.route(
    "/admin/payroll/<int:payroll_id>/pay",
    methods=["POST"]
)
@require_admin
def pay_payroll(payroll_id):

    conn = None

    try:

        conn = get_db()

        with conn.cursor() as cur:

            # =================================================
            # GET PAYROLL + APPLICANT
            # =================================================

            cur.execute(
                """
                SELECT
                    p.id,
                    p.application_id,
                    p.payroll_month,
                    p.net_salary,
                    p.payment_status,

                    a.first_name,
                    a.middle_name,
                    a.last_name,
                    a.status AS application_status

                FROM payroll p

                INNER JOIN applications a
                    ON a.id = p.application_id

                WHERE p.id = %s

                LIMIT 1
                """,
                (payroll_id,)
            )

            payroll = cur.fetchone()

            if not payroll:

                flash(
                    "Payroll record not found.",
                    "error"
                )

                return redirect(
                    url_for("admin_payroll")
                )


            # =================================================
            # ONLY APPROVED APPLICANTS
            # =================================================

            if (
                not payroll["application_status"]
                or payroll["application_status"].strip().lower()
                != "approved"
            ):

                flash(
                    "Payroll can only be paid for approved applicants.",
                    "error"
                )

                return redirect(
                    url_for("admin_payroll")
                )


            # =================================================
            # PREVENT DOUBLE PAYMENT
            # =================================================

            if (
                payroll["payment_status"]
                and payroll["payment_status"].strip().lower()
                == "paid"
            ):

                flash(
                    "This payroll has already been paid.",
                    "warning"
                )

                return redirect(
                    url_for("admin_payroll")
                )


            # =================================================
            # MARK PAYROLL AS PAID
            # =================================================

            cur.execute(
                """
                UPDATE payroll

                SET
                    payment_status = 'Paid',
                    paid_at = CURRENT_TIMESTAMP,
                    updated_at = CURRENT_TIMESTAMP

                WHERE id = %s
                """,
                (payroll_id,)
            )


            # =================================================
            # APPLICANT NOTIFICATION
            # =================================================

            try:

                # Check whether notifications table exists
                cur.execute(
                    """
                    SELECT EXISTS (
                        SELECT 1
                        FROM information_schema.tables
                        WHERE table_schema = 'public'
                        AND table_name = 'notifications'
                    ) AS exists
                    """
                )

                notification_table = cur.fetchone()


                if (
                    notification_table
                    and notification_table["exists"]
                ):

                    employee_name = " ".join(
                        part
                        for part in [
                            payroll["first_name"],
                            payroll["middle_name"],
                            payroll["last_name"]
                        ]
                        if part
                    )


                    cur.execute(
                        """
                        INSERT INTO notifications (
                            application_id,
                            title,
                            message,
                            created_at
                        )

                        VALUES (
                            %s,
                            %s,
                            %s,
                            CURRENT_TIMESTAMP
                        )
                        """,
                        (
                            payroll["application_id"],

                            "Salary Payment",

                            (
                                f"Dear {employee_name}, "
                                f"your salary for "
                                f"{payroll['payroll_month']} "
                                f"has been marked as paid. "
                                f"Net salary: "
                                f"₦{float(payroll['net_salary'] or 0):,.2f}"
                            )
                        )
                    )

            except Exception:

                # Notification failure should NOT
                # prevent the salary payment.

                app.logger.exception(
                    "Unable to create payroll notification."
                )


        # =====================================================
        # COMMIT PAYMENT
        # =====================================================

        conn.commit()


        flash(
            "Payroll marked as paid successfully.",
            "success"
        )


    except Exception:

        if conn:
            conn.rollback()

        app.logger.exception(
            "Error paying payroll."
        )

        flash(
            "Unable to process payroll payment.",
            "error"
        )


    finally:

        if conn:
            conn.close()


    return redirect(
        url_for("admin_payroll")
    )

# ============================================================
# APPLICANT PAYROLL
# ============================================================
@app.route("/applicant/payroll")
def applicant_payroll():
    """
    Display payroll records for the currently logged-in applicant.

    Only approved applicants can access payroll information.
    """

    application_id = session.get("applicant_id")

    if not application_id:
        flash(
            "Please log in to your applicant portal first.",
            "warning"
        )
        return redirect(url_for("applicant_login"))

    conn = None

    try:
        conn = get_db()

        with conn.cursor() as cur:

            # =========================================================
            # LOAD APPLICANT
            # =========================================================
            cur.execute("""
                SELECT
                    id,
                    application_number,
                    first_name,
                    middle_name,
                    last_name,
                    position_applied,
                    status
                FROM applications
                WHERE id = %s
                LIMIT 1
            """, (application_id,))

            application = cur.fetchone()

            if not application:
                flash(
                    "Applicant record could not be found.",
                    "danger"
                )
                return redirect(
                    url_for("applicant_login")
                )

            # =========================================================
            # CHECK APPROVAL STATUS
            # =========================================================
            application_status = str(
                application["status"] or ""
            ).strip().lower()

            if application_status != "approved":
                flash(
                    "Payroll information is available only to approved applicants.",
                    "warning"
                )
                return redirect(
                    url_for("applicant_portal")
                )

            # =========================================================
            # LOAD PAYROLL RECORDS
            # =========================================================
            cur.execute("""
                SELECT
                    id,
                    application_id,
                    payroll_month,
                    basic_salary,
                    allowance,
                    bonus,
                    deduction,
                    net_salary,
                    payment_status,
                    paid_at,
                    created_at,
                    updated_at
                FROM payroll
                WHERE application_id = %s
                ORDER BY
                    created_at DESC,
                    id DESC
            """, (application_id,))

            payrolls = cur.fetchall()

            # =========================================================
            # PAYROLL SUMMARY
            # =========================================================
            cur.execute("""
                SELECT
                    COUNT(*) AS total_records,
                    COALESCE(SUM(basic_salary), 0) AS total_basic_salary,
                    COALESCE(SUM(allowance), 0) AS total_allowance,
                    COALESCE(SUM(bonus), 0) AS total_bonus,
                    COALESCE(SUM(deduction), 0) AS total_deduction,
                    COALESCE(SUM(net_salary), 0) AS total_net_salary
                FROM payroll
                WHERE application_id = %s
            """, (application_id,))

            payroll_summary = cur.fetchone()

            # =========================================================
            # TOTAL PAID
            # =========================================================
            cur.execute("""
                SELECT
                    COALESCE(SUM(net_salary), 0) AS total_paid
                FROM payroll
                WHERE application_id = %s
                  AND LOWER(TRIM(payment_status)) = 'paid'
            """, (application_id,))

            paid_row = cur.fetchone()

            total_paid = (
                paid_row["total_paid"]
                if paid_row
                else 0
            )

            # =========================================================
            # TOTAL PENDING
            # =========================================================
            cur.execute("""
                SELECT
                    COALESCE(SUM(net_salary), 0) AS total_pending
                FROM payroll
                WHERE application_id = %s
                  AND LOWER(TRIM(payment_status)) = 'pending'
            """, (application_id,))

            pending_row = cur.fetchone()

            total_pending = (
                pending_row["total_pending"]
                if pending_row
                else 0
            )

        # =============================================================
        # RENDER PAYROLL PAGE
        # =============================================================
        return render_template(
            "applicant_payroll.html",
            application=application,
            applicant=application,
            payrolls=payrolls,
            payroll_summary=payroll_summary,
            total_paid=total_paid,
            total_pending=total_pending
        )

    except Exception:
        if conn:
            conn.rollback()

        app.logger.exception(
            "Error loading applicant payroll."
        )

        flash(
            "Unable to load your payroll information at the moment.",
            "danger"
        )

        return redirect(
            url_for("applicant_portal")
        )

    finally:
        if conn:
            conn.close()

# ============================================================
# APPLICANT PAYSLIP
# ============================================================

# ============================================================
# APPLICANT PAYSLIP
# ============================================================

@app.route(
    "/applicant/payslip/<int:payroll_id>",
    methods=["GET"]
)
def applicant_payslip(payroll_id):

    """
    Generate a professional applicant payslip PDF.

    Each page receives a PAID watermark when payment
    has actually been confirmed.
    """

    applicant_id = session.get("applicant_id")

    if not applicant_id:
        flash(
            "Please log in to your applicant portal first.",
            "warning"
        )
        return redirect(url_for("applicant_login"))

    conn = None

    try:
        conn = get_db()

        with conn.cursor() as cur:

            # =================================================
            # GET PAYROLL AND APPLICANT
            # =================================================

            cur.execute(
                """
                SELECT
                    p.id,
                    p.application_id,
                    p.payroll_month,
                    p.basic_salary,
                    p.allowance,
                    p.bonus,
                    p.deduction,
                    p.other_deduction,
                    p.other_deduction_reason,
                    p.net_salary,
                    p.payment_status,
                    p.paid_at,
                    p.created_at,
                
                    COALESCE(
                        (
                            SELECT SUM(ld.deduction_amount)
                            FROM late_deductions ld
                            WHERE ld.payroll_id = p.id
                        ),
                        0
                    ) AS attendance_deduction,
                
                    a.application_number,
                    a.first_name,
                    a.middle_name,
                    a.last_name,
                    a.position_applied,
                    a.phone,
                    a.email,
                    a.address,
                    a.status AS application_status,
                    a.passport_url,
                    a.passport_filename
                
                FROM payroll p
                
                INNER JOIN applications a
                    ON a.id = p.application_id
                
                WHERE p.id = %s
                  AND p.application_id = %s
                
                LIMIT 1
                """,
                (
                    payroll_id,
                    applicant_id
                )
            )

            payroll = cur.fetchone()

            if not payroll:
                flash(
                    "Payslip not found or access denied.",
                    "error"
                )
                return redirect(
                    url_for("applicant_payroll")
                )

            # =================================================
            # APPROVED APPLICANTS ONLY
            # =================================================

            application_status = str(
                payroll["application_status"] or ""
            ).strip().lower()

            if application_status != "approved":
                flash(
                    "Payslips are only available to approved applicants.",
                    "warning"
                )
                return redirect(
                    url_for("applicant_payroll")
                )

            # =================================================
            # COMPANY SETTINGS
            # =================================================

            company_name = "AV KING VET DRUG VENTURE"
            company_email = ""
            company_phone = ""
            company_address = ""
            company_logo_url = None

            try:
                cur.execute(
                    """
                    SELECT
                        company_name,
                        company_email,
                        company_phone,
                        company_address,
                        logo
                    FROM company_settings
                    ORDER BY id ASC
                    LIMIT 1
                    """
                )

                settings = cur.fetchone()

                if settings:
                    company_name = (
                        settings["company_name"]
                        or company_name
                    )

                    company_email = (
                        settings["company_email"] or ""
                    )

                    company_phone = (
                        settings["company_phone"] or ""
                    )

                    company_address = (
                        settings["company_address"] or ""
                    )

                    company_logo_url = (
                        settings["logo"] or None
                    )

            except Exception:
                app.logger.exception(
                    "Unable to load company settings for payslip."
                )

    except Exception:
        if conn:
            conn.rollback()

        app.logger.exception(
            "Error loading applicant payslip %s.",
            payroll_id
        )

        flash(
            "Unable to load your payslip.",
            "error"
        )

        return redirect(
            url_for("applicant_payroll")
        )

    finally:
        if conn:
            conn.close()

    # =========================================================
    # CREATE TEMPORARY PDF
    # =========================================================

    temp_file = tempfile.NamedTemporaryFile(
        suffix=".pdf",
        delete=False
    )

    pdf_path = temp_file.name
    temp_file.close()

    # =========================================================
    # DOWNLOAD CLOUDINARY IMAGES
    # =========================================================

    def download_cloudinary_image(image_url, prefix):

        if not image_url:
            return None

        try:
            response = requests.get(
                image_url,
                timeout=15
            )

            response.raise_for_status()

            image_file = tempfile.NamedTemporaryFile(
                suffix=".jpg",
                prefix=prefix,
                delete=False
            )

            image_file.write(response.content)
            image_file.close()

            return image_file.name

        except Exception:
            app.logger.exception(
                "Unable to download image from Cloudinary."
            )
            return None

    logo_path = None
    passport_path = None

    try:

        # =====================================================
        # DOWNLOAD COMPANY LOGO
        # =====================================================

        logo_path = download_cloudinary_image(
            company_logo_url,
            "company_logo_"
        )

        # =====================================================
        # DOWNLOAD APPLICANT PASSPORT
        # =====================================================
        # =====================================================
        # DOWNLOAD APPLICANT PASSPORT
        # SUPPORT CLOUDINARY AND OLD LOCAL UPLOADS
        # =====================================================
        
        passport_path = None
        
        passport_url = (
            payroll.get("passport_url")
            or payroll.get("passport_filename")
            or ""
        )
        
        passport_url = str(passport_url).strip()
        
        if passport_url:
        
            if passport_url.startswith(("http://", "https://")):
        
                passport_path = download_cloudinary_image(
                    passport_url,
                    "applicant_passport_"
                )
        
            else:
        
                passport_filename = os.path.basename(
                    passport_url
                )
        
                local_passport_path = os.path.join(
                    app.root_path,
                    "static",
                    "uploads",
                    passport_filename
                )
        
                if os.path.isfile(local_passport_path):
        
                    passport_path = local_passport_path
        
                else:
        
                    app.logger.warning(
                        "Applicant passport file not found: %s",
                        passport_filename
                    )

        # =====================================================
        # DOCUMENT SETTINGS
        # =====================================================

        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=16 * mm,
            bottomMargin=20 * mm,
            title=(
                f"Payslip - "
                f"{payroll['application_number']}"
            ),
            author=company_name
        )

        styles = getSampleStyleSheet()

        # =====================================================
        # PROFESSIONAL STYLES
        # =====================================================

        company_style = ParagraphStyle(
            "CompanyName",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=17,
            leading=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#111827"),
            spaceAfter=3
        )

        subtitle_style = ParagraphStyle(
            "CompanySubtitle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#6b7280"),
            spaceAfter=2
        )

        document_title_style = ParagraphStyle(
            "DocumentTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=18,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#111827"),
            spaceBefore=12,
            spaceAfter=3
        )

        reference_style = ParagraphStyle(
            "Reference",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#6b7280"),
            spaceAfter=12
        )

        section_style = ParagraphStyle(
            "Section",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=13,
            textColor=colors.HexColor("#111827"),
            spaceBefore=10,
            spaceAfter=7
        )

        normal_style = ParagraphStyle(
            "NormalSmall",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#374151")
        )

        label_style = ParagraphStyle(
            "Label",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#4b5563")
        )

        value_style = ParagraphStyle(
            "Value",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=11,
            textColor=colors.HexColor("#111827")
        )

        amount_style = ParagraphStyle(
            "Amount",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=11,
            alignment=TA_RIGHT,
            textColor=colors.HexColor("#111827")
        )

        net_style = ParagraphStyle(
            "NetAmount",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            alignment=TA_RIGHT,
            textColor=colors.HexColor("#111827")
        )

        # =====================================================
        # CONTENT
        # =====================================================

        content = []

        # =====================================================
        # COMPANY HEADER
        # =====================================================

        header_left = []

        if logo_path:
            try:
                logo = Image(
                    logo_path,
                    width=28 * mm,
                    height=28 * mm
                )
                logo.hAlign = "LEFT"
                header_left.append(logo)

            except Exception:
                app.logger.exception(
                    "Unable to place company logo on payslip."
                )

        if not header_left:
            header_left.append(
                Paragraph(
                    "<b>AV KING</b>",
                    ParagraphStyle(
                        "LogoFallback",
                        parent=styles["Normal"],
                        fontSize=13,
                        leading=15,
                        textColor=colors.HexColor("#111827")
                    )
                )
            )

        header_center = [
            Paragraph(
                company_name,
                company_style
            ),
            Paragraph(
                "VETERINARY BUSINESS SUITE",
                subtitle_style
            )
        ]

        if company_address:
            header_center.append(
                Paragraph(
                    str(company_address),
                    subtitle_style
                )
            )

        contact_line = []

        if company_phone:
            contact_line.append(str(company_phone))

        if company_email:
            contact_line.append(str(company_email))

        if contact_line:
            header_center.append(
                Paragraph(
                    " | ".join(contact_line),
                    subtitle_style
                )
            )

        header_right = []

        if passport_path:
            try:
                passport = Image(
                    passport_path,
                    width=27 * mm,
                    height=34 * mm
                )
                passport.hAlign = "RIGHT"
                header_right.append(passport)

            except Exception:
                app.logger.exception(
                    "Unable to place passport on payslip."
                )

        if not header_right:
            header_right.append(
                Paragraph(
                    "PASSPORT<br/>PHOTO",
                    ParagraphStyle(
                        "PassportFallback",
                        parent=styles["Normal"],
                        alignment=TA_CENTER,
                        fontSize=7,
                        leading=9,
                        textColor=colors.HexColor("#9ca3af")
                    )
                )
            )

        header_table = Table(
            [[
                header_left,
                header_center,
                header_right
            ]],
            colWidths=[
                38 * mm,
                108 * mm,
                32 * mm
            ]
        )

        header_table.setStyle(
            TableStyle([
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "ALIGN",
                    (0, 0),
                    (0, 0),
                    "LEFT"
                ),
                (
                    "ALIGN",
                    (1, 0),
                    (1, 0),
                    "CENTER"
                ),
                (
                    "ALIGN",
                    (2, 0),
                    (2, 0),
                    "RIGHT"
                ),
                (
                    "BOX",
                    (2, 0),
                    (2, 0),
                    0.5,
                    colors.HexColor("#d1d5db")
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    3
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    3
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    3
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    3
                )
            ])
        )

        content.append(header_table)

        # =====================================================
        # PAYSLIP TITLE
        # =====================================================

        content.append(
            Paragraph(
                "OFFICIAL SALARY PAYSLIP",
                document_title_style
            )
        )

        content.append(
            Paragraph(
                (
                    "Payroll Reference: "
                    f"<b>{payroll['application_number']}</b>"
                ),
                reference_style
            )
        )

        # =====================================================
        # EMPLOYEE INFORMATION
        # =====================================================

        content.append(
            Paragraph(
                "EMPLOYEE INFORMATION",
                section_style
            )
        )

        fullname = " ".join(
            str(part).strip()
            for part in [
                payroll["first_name"],
                payroll["middle_name"],
                payroll["last_name"]
            ]
            if part
        )

        employee_data = [
            [
                Paragraph("Employee Name", label_style),
                Paragraph(fullname or "—", value_style),
                Paragraph("Payroll Month", label_style),
                Paragraph(
                    str(payroll["payroll_month"] or "—"),
                    value_style
                )
            ],
            [
                Paragraph("Application No.", label_style),
                Paragraph(
                    str(payroll["application_number"] or "—"),
                    value_style
                ),
                Paragraph("Position", label_style),
                Paragraph(
                    str(payroll["position_applied"] or "—"),
                    value_style
                )
            ],
            [
                Paragraph("Phone", label_style),
                Paragraph(
                    str(payroll["phone"] or "—"),
                    value_style
                ),
                Paragraph("Email", label_style),
                Paragraph(
                    str(payroll["email"] or "—"),
                    value_style
                )
            ]
        ]

        employee_table = Table(
            employee_data,
            colWidths=[
                32 * mm,
                52 * mm,
                32 * mm,
                62 * mm
            ]
        )

        employee_table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.HexColor("#f3f4f6")
                ),
                (
                    "BACKGROUND",
                    (2, 0),
                    (2, -1),
                    colors.HexColor("#f3f4f6")
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#d1d5db")
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                )
            ])
        )

        content.append(employee_table)

        # =====================================================
        # SALARY BREAKDOWN
        # =====================================================

        content.append(
            Paragraph(
                "SALARY BREAKDOWN",
                section_style
            )
        )

        # =====================================================
        # SALARY BREAKDOWN
        # =====================================================
        
        from decimal import Decimal
        
        basic_salary = Decimal(
            str(payroll["basic_salary"] or 0)
        )
        
        allowance = Decimal(
            str(payroll["allowance"] or 0)
        )
        
        bonus = Decimal(
            str(payroll["bonus"] or 0)
        )
        
        total_deduction = Decimal(
            str(payroll["deduction"] or 0)
        )
        
        stored_other_deduction = Decimal(
            str(payroll["other_deduction"] or 0)
        )
        
        linked_attendance_deduction = Decimal(
            str(payroll["attendance_deduction"] or 0)
        )
        
        net_salary = Decimal(
            str(payroll["net_salary"] or 0)
        )
        
        other_deduction_reason = (
            payroll.get("other_deduction_reason") or ""
        ).strip()
        
        # =====================================================
        # SEPARATE ATTENDANCE AND OTHER DEDUCTIONS
        # =====================================================
        
        if linked_attendance_deduction > 0:
        
            attendance_deduction = min(
                linked_attendance_deduction,
                total_deduction
            )
        
            other_deduction = max(
                Decimal("0"),
                total_deduction - attendance_deduction
            )
        
        else:
        
            # Fallback for older payroll records that may not
            # have attendance deductions linked to their payroll ID.
        
            other_deduction = min(
                stored_other_deduction,
                total_deduction
            )
        
            attendance_deduction = max(
                Decimal("0"),
                total_deduction - other_deduction
            )
        
        # Use the stored total deduction as the authoritative amount.
        gross_earnings = (
            basic_salary + allowance + bonus
        )
        
        # =====================================================
        # OTHER DEDUCTION DESCRIPTION
        # =====================================================
        
        other_deduction_label = "Other Deduction"
        
        if other_deduction_reason:
        
            other_deduction_label = (
                "Other Deduction<br/>"
                f'<font size="7">Reason: {escape(other_deduction_reason)}</font>'
            )
        
        # =====================================================
        # SALARY TABLE
        # =====================================================
        
        salary_data = [
        
            [
                Paragraph(
                    "<b>Description</b>",
                    normal_style
                ),
        
                Paragraph(
                    "<b>Amount (NGN)</b>",
                    ParagraphStyle(
                        "HeaderAmount",
                        parent=normal_style,
                        alignment=TA_RIGHT,
                        textColor=colors.white
                    )
                )
            ],
        
            [
                Paragraph("Basic Salary", normal_style),
        
                Paragraph(
                    f"NGN {basic_salary:,.2f}",
                    amount_style
                )
            ],
        
            [
                Paragraph("Allowance", normal_style),
        
                Paragraph(
                    f"NGN {allowance:,.2f}",
                    amount_style
                )
            ],
        
            [
                Paragraph("Bonus", normal_style),
        
                Paragraph(
                    f"NGN {bonus:,.2f}",
                    amount_style
                )
            ],
        
            [
                Paragraph("<b>GROSS EARNINGS</b>", normal_style),
        
                Paragraph(
                    f"<b>NGN {gross_earnings:,.2f}</b>",
                    amount_style
                )
            ],
        
            [
                Paragraph(
                    "Attendance / Lateness Deduction",
                    normal_style
                ),
        
                Paragraph(
                    f"NGN {attendance_deduction:,.2f}",
                    amount_style
                )
            ],
        
            [
                Paragraph(
                    other_deduction_label,
                    normal_style
                ),
        
                Paragraph(
                    f"NGN {other_deduction:,.2f}",
                    amount_style
                )
            ],
        
            [
                Paragraph(
                    "<b>TOTAL DEDUCTIONS</b>",
                    normal_style
                ),
        
                Paragraph(
                    f"<b>NGN {total_deduction:,.2f}</b>",
                    amount_style
                )
            ],
        
            [
                Paragraph(
                    "<b>NET SALARY</b>",
                    normal_style
                ),
        
                Paragraph(
                    f"<b>NGN {net_salary:,.2f}</b>",
                    net_style
                )
            ]
        
        ]
        salary_table = Table(
            salary_data,
            colWidths=[
                115 * mm,
                63 * mm
            ]
        )

        salary_table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#111827")
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#d1d5db")
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "BACKGROUND",
                    (0, -1),
                    (-1, -1),
                    colors.HexColor("#f3f4f6")
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                )
            ])
        )

        content.append(salary_table)

        # =====================================================
        # PAYMENT INFORMATION
        # =====================================================

        content.append(
            Paragraph(
                "PAYMENT INFORMATION",
                section_style
            )
        )

        payment_status = str(
            payroll["payment_status"] or "Pending"
        ).strip()

        if payroll["paid_at"]:
            payment_date = payroll["paid_at"].strftime(
                "%d %B %Y, %I:%M %p"
            )
        else:
            payment_date = "Not yet paid"

        payment_data = [
            [
                Paragraph("Payment Status", label_style),
                Paragraph(
                    f"<b>{payment_status}</b>",
                    value_style
                )
            ],
            [
                Paragraph("Payment Date", label_style),
                Paragraph(payment_date, value_style)
            ]
        ]

        payment_table = Table(
            payment_data,
            colWidths=[
                48 * mm,
                130 * mm
            ]
        )

        payment_table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.HexColor("#f3f4f6")
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#d1d5db")
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                )
            ])
        )

        content.append(payment_table)

        # =====================================================
        # IMPORTANT NOTICE
        # =====================================================

        content.append(Spacer(1, 15))

        notice_data = [[
            Paragraph(
                (
                    "<b>IMPORTANT NOTICE</b><br/>"
                    "This document is an official electronic "
                    "payroll record generated by the "
                    "AV KING VET DRUG VENTURE staff "
                    "management system."
                ),
                ParagraphStyle(
                    "Notice",
                    parent=normal_style,
                    fontSize=8,
                    leading=11
                )
            )
        ]]

        notice_table = Table(
            notice_data,
            colWidths=[178 * mm]
        )

        notice_table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor("#f8fafc")
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#cbd5e1")
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    10
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    10
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                )
            ])
        )

        content.append(notice_table)

        content.append(Spacer(1, 14))

        content.append(
            Paragraph(
                (
                    f"{company_name} - "
                    "Official Payroll Document"
                ),
                ParagraphStyle(
                    "Footer",
                    parent=styles["Normal"],
                    alignment=TA_CENTER,
                    fontSize=7.5,
                    leading=10,
                    textColor=colors.HexColor("#9ca3af")
                )
            )
        )

        # =====================================================
        # PAID STATUS CHECK
        # =====================================================

        payment_status_for_stamp = str(
            payroll["payment_status"] or ""
        ).strip().lower()

        # =====================================================
        # PAGE WATERMARK AND FOOTER
        # =====================================================

        def draw_payslip_page(canvas, document):

            canvas.saveState()

            page_width, page_height = A4

            # ---------------------------------------------
            # CENTRE PAID WATERMARK
            # ---------------------------------------------

            # ---------------------------------------------
            # CENTRE PAID / PENDING WATERMARK
            # ---------------------------------------------

            if payment_status_for_stamp == "paid":
                stamp_text = "PAID"
                stamp_color = colors.HexColor("#16a34a")
            else:
                stamp_text = "PENDING"
                stamp_color = colors.HexColor("#dc2626")

            canvas.saveState()

            canvas.translate(
                page_width / 2,
                page_height / 2
            )

            canvas.rotate(35)

            canvas.setFont(
                "Helvetica-Bold",
                76
            )

            canvas.setFillColor(stamp_color)

            try:
                canvas.setFillAlpha(0.14)
            except Exception:
                pass

            canvas.drawCentredString(
                0,
                0,
                stamp_text
            )

            canvas.restoreState()


            # ---------------------------------------------
            # PAGE FOOTER LINE
            # ---------------------------------------------

            canvas.setStrokeColor(
                colors.HexColor("#d1d5db")
            )

            canvas.setLineWidth(0.5)

            canvas.line(
                18 * mm,
                15 * mm,
                page_width - 18 * mm,
                15 * mm
            )

            # ---------------------------------------------
            # FOOTER COMPANY NAME
            # ---------------------------------------------

            canvas.setFont(
                "Helvetica",
                7
            )

            canvas.setFillColor(
                colors.HexColor("#64748b")
            )

            canvas.drawString(
                18 * mm,
                10 * mm,
                f"{company_name} | Official Payroll Record"
            )

            # ---------------------------------------------
            # PAGE NUMBER
            # ---------------------------------------------

            canvas.drawRightString(
                page_width - 18 * mm,
                10 * mm,
                f"Page {document.page}"
            )

            canvas.restoreState()

        # =====================================================
        # BUILD PDF WITH WATERMARK ON EVERY PAGE
        # =====================================================

        doc.build(
            content,
            onFirstPage=draw_payslip_page,
            onLaterPages=draw_payslip_page
        )

        # =====================================================
        # DOWNLOAD FILE
        # =====================================================

        safe_application_number = str(
            payroll["application_number"]
            or payroll["id"]
        ).replace("/", "-")

        safe_month = str(
            payroll["payroll_month"]
            or "Payroll"
        ).replace("/", "-").replace(" ", "-")

        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=(
                f"Payslip-"
                f"{safe_application_number}-"
                f"{safe_month}.pdf"
            ),
            mimetype="application/pdf"
        )

    except Exception:

        app.logger.exception(
            "Error generating applicant payslip PDF."
        )

        flash(
            "Unable to generate payslip.",
            "error"
        )

        return redirect(
            url_for("applicant_payroll")
        )

    finally:

        # =====================================================
        # CLEAN TEMPORARY FILES
        # =====================================================

        for file_path in [
            pdf_path,
            logo_path,
            passport_path
        ]:

            if file_path:

                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)

                except Exception:
                    pass

@app.route(
    "/admin/payroll/delete/<int:payroll_id>",
    methods=["POST"]
)
@require_admin
def delete_payroll(payroll_id):

    conn = None

    try:

        conn = get_db()

        with conn.cursor() as cur:

            # =====================================================
            # GET PAYROLL RECORD
            # =====================================================

            cur.execute(
                """
                SELECT
                    id,
                    application_id,
                    payroll_month,
                    payment_status
                FROM payroll
                WHERE id = %s
                LIMIT 1
                """,
                (payroll_id,)
            )

            payroll = cur.fetchone()

            if not payroll:

                flash(
                    "Payroll record not found.",
                    "error"
                )

                return redirect(
                    url_for("admin_payroll")
                )


            # =====================================================
            # PREVENT DELETION OF PAID PAYROLL
            # =====================================================

            payment_status = str(
                payroll["payment_status"] or ""
            ).strip().lower()

            if payment_status == "paid":

                flash(
                    "Paid payroll cannot be deleted.",
                    "error"
                )

                return redirect(
                    url_for("admin_payroll")
                )


            # =====================================================
            # DELETE PAYROLL
            # =====================================================

            cur.execute(
                """
                DELETE FROM payroll
                WHERE id = %s
                """,
                (payroll_id,)
            )


            # =====================================================
            # VERIFY DELETE
            # =====================================================

            if cur.rowcount != 1:

                raise ValueError(
                    "Payroll record could not be deleted."
                )


            # =====================================================
            # COMMIT
            # =====================================================

            conn.commit()


        flash(
            "Payroll record deleted successfully.",
            "success"
        )

        return redirect(
            url_for("admin_payroll")
        )


    # =============================================================
    # EXPECTED ERRORS
    # =============================================================

    except ValueError as e:

        if conn:
            conn.rollback()

        flash(
            str(e),
            "error"
        )

        return redirect(
            url_for("admin_payroll")
        )


    # =============================================================
    # DATABASE / UNEXPECTED ERRORS
    # =============================================================

    except Exception:

        if conn:
            conn.rollback()

        app.logger.exception(
            "Error deleting payroll record %s.",
            payroll_id
        )

        flash(
            "Unable to delete payroll record. Please try again.",
            "error"
        )

        return redirect(
            url_for("admin_payroll")
        )


    # =============================================================
    # CLOSE DATABASE
    # =============================================================

    finally:

        if conn:
            conn.close()



@app.route(
    "/admin/payroll/<int:payroll_id>/payslip",
    methods=["GET"]
)
@require_admin
def admin_print_payslip(payroll_id):

    conn = None

    try:
        conn = get_db()

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    p.id,
                    p.application_id,
                    p.payroll_month,
                    p.basic_salary,
                    p.allowance,
                    p.bonus,
                    p.deduction,
                    p.other_deduction,
                    p.other_deduction_reason,
                    p.net_salary,
                    p.payment_status,
                    p.paid_at,
                    p.created_at,

                    COALESCE(
                        (
                            SELECT SUM(ld.deduction_amount)
                            FROM late_deductions ld
                            WHERE ld.payroll_id = p.id
                        ),
                        0
                    ) AS attendance_deduction,

                    a.application_number,
                    a.first_name,
                    a.middle_name,
                    a.last_name,
                    a.position_applied,
                    a.phone,
                    a.email,
                    a.address,
                    a.status AS application_status,
                    a.passport_url,
                    a.passport_filename

                FROM payroll p

                INNER JOIN applications a
                    ON a.id = p.application_id

                WHERE p.id = %s

                LIMIT 1
                """,
                (payroll_id,)
            )

            payroll = cur.fetchone()

            if not payroll:
                flash(
                    "Payroll record not found.",
                    "error"
                )
                return redirect(url_for("admin_payroll"))

            if (
                not payroll["application_status"]
                or payroll["application_status"].strip().lower()
                != "approved"
            ):
                flash(
                    "Payslip is only available for approved applicants.",
                    "error"
                )
                return redirect(url_for("admin_payroll"))

            # ---------------------------------------------
            # RESOLVE APPLICANT PASSPORT PHOTO
            # ---------------------------------------------

            passport_image_url = None

            passport_url = (
                payroll.get("passport_url") or ""
            ).strip()

            passport_filename = (
                payroll.get("passport_filename") or ""
            ).strip()

            if passport_url.startswith(("http://", "https://")):
                passport_image_url = passport_url

            elif passport_filename.startswith(("http://", "https://")):
                passport_image_url = passport_filename

            else:
                local_filename = (
                    passport_filename or passport_url
                )

                if local_filename:
                    clean_filename = os.path.basename(
                        local_filename
                    )

                    local_path = os.path.join(
                        app.root_path,
                        "static",
                        "uploads",
                        clean_filename
                    )

                    if os.path.isfile(local_path):
                        passport_image_url = url_for(
                            "static",
                            filename="uploads/" + clean_filename
                        )

            # ---------------------------------------------
            # SEPARATE ATTENDANCE AND OTHER DEDUCTIONS
            # ---------------------------------------------

            from decimal import Decimal

            total_deduction = Decimal(
                str(payroll["deduction"] or 0)
            )

            stored_other_deduction = Decimal(
                str(payroll["other_deduction"] or 0)
            )

            linked_attendance_deduction = Decimal(
                str(payroll["attendance_deduction"] or 0)
            )

            if linked_attendance_deduction > 0:

                attendance_deduction = min(
                    linked_attendance_deduction,
                    total_deduction
                )

                other_deduction = max(
                    Decimal("0"),
                    total_deduction - attendance_deduction
                )

            else:

                other_deduction = min(
                    stored_other_deduction,
                    total_deduction
                )

                attendance_deduction = max(
                    Decimal("0"),
                    total_deduction - other_deduction
                )

            # Add calculated values for the template.
            payroll["attendance_deduction"] = attendance_deduction
            payroll["other_deduction"] = other_deduction
            payroll["total_deduction"] = total_deduction
            payroll["passport_image_url"] = passport_image_url

        return render_template(
            "admin_payslip.html",
            payroll=payroll
        )

    except Exception:

        if conn:
            conn.rollback()

        app.logger.exception(
            "Error loading admin payslip %s.",
            payroll_id
        )

        flash(
            "Unable to load the payslip.",
            "error"
        )

        return redirect(url_for("admin_payroll"))

    finally:

        if conn:
            conn.close()

# ============================================================
# INITIALIZE DATABASE
# ============================================================
with app.app_context():
    init_db()
    create_initial_admin()
# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(
            os.getenv(
                "PORT",
                5000
            )
        ),
        debug=True
    )
