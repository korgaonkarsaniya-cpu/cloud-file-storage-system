
import uuid
import traceback
from io import BytesIO

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from werkzeug.utils import secure_filename

from app import db
from app.models import User, File, Activity

from app.s3_service import (
    upload_file_to_s3,
    download_file_from_s3,
    generate_share_url,
    delete_file_from_s3
)

auth = Blueprint("auth", __name__)

# ALLOWED FILE TYPES
ALLOWED_EXTENSIONS = {
    "pdf", "txt", "doc", "docx", "xls", "xlsx",
    "ppt", "pptx", "csv",
    "png", "jpg", "jpeg", "gif", "webp",
    "mp3", "wav", "mp4", "mov",
    "zip"
}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# ACTIVITY LOGGING HELPER
def log_activity(user_id, action, details):
    try:
        activity = Activity(
            user_id=user_id,
            action=action,
            details=details
        )

        db.session.add(activity)
        db.session.commit()

        print("ACTIVITY LOGGED:", action)

    except Exception as error:
        db.session.rollback()
        print("ACTIVITY LOG ERROR:", repr(error))


# REGISTER
@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("All fields are required.")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing_user:
            flash("Username or email already exists.")
            return redirect(url_for("auth.register"))

        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )

        try:
            db.session.add(new_user)
            db.session.commit()

            log_activity(
                new_user.id,
                "Registration",
                "New user registered"
            )

            flash("Registration successful! Please log in.")
            return redirect(url_for("auth.login"))

        except Exception as error:
            db.session.rollback()
            print("REGISTRATION ERROR:", repr(error))
            flash("Registration failed. Please try again.")

    return render_template("register.html")


# LOGIN
@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):

            login_user(user)

            log_activity(
                user.id,
                "Login",
                "User logged in successfully"
            )

            print("LOGIN SUCCESSFUL:", user.username)

            return redirect(url_for("auth.dashboard"))

        print("LOGIN FAILED: Invalid credentials")
        flash("Invalid email or password.")

    return render_template("login.html")


# DASHBOARD
@auth.route("/dashboard")
@login_required
def dashboard():

    user_files = File.query.filter_by(
        user_id=current_user.id
    ).order_by(File.uploaded_at.desc()).all()

    return render_template(
        "dashboard.html",
        files=user_files
    )


# ACTIVITY HISTORY
@auth.route("/activity")
@login_required
def activity_history():

    activities = Activity.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Activity.timestamp.desc()
    ).all()

    return render_template(
        "activity.html",
        activities=activities
    )


# UPLOAD FILE
@auth.route("/upload", methods=["POST"])
@login_required
def upload():

    print("\n========== FILE UPLOAD STARTED ==========")

    uploaded_file = request.files.get("file")

    if not uploaded_file or not uploaded_file.filename:
        flash("Please select a file.")
        return redirect(url_for("auth.dashboard"))

    original_filename = secure_filename(uploaded_file.filename)

    if not original_filename:
        flash("Invalid filename.")
        return redirect(url_for("auth.dashboard"))

    # CHECK FILE EXTENSION
    if not allowed_file(original_filename):
        flash(
            "This file type is not allowed. "
            "Please upload a supported document, image, audio, video, or ZIP file."
        )
        return redirect(url_for("auth.dashboard"))

    file_content = uploaded_file.read()

    if not file_content:
        flash("Empty files are not allowed.")
        return redirect(url_for("auth.dashboard"))

    file_size = len(file_content)

    if file_size > 10 * 1024 * 1024:
        flash("File size cannot exceed 10 MB.")
        return redirect(url_for("auth.dashboard"))

    object_key = (
        f"user_{current_user.id}/"
        f"{uuid.uuid4().hex}_{original_filename}"
    )

    s3_upload_completed = False

    try:
        uploaded_file.stream.seek(0)

        upload_file_to_s3(
            uploaded_file.stream,
            object_key
        )

        s3_upload_completed = True
        print("S3 UPLOAD SUCCESSFUL")

        new_file = File(
            filename=original_filename,
            s3_key=object_key,
            file_size=file_size,
            content_type=(
                uploaded_file.content_type or
                "application/octet-stream"
            ),
            user_id=current_user.id
        )

        db.session.add(new_file)
        db.session.commit()

        log_activity(
            current_user.id,
            "Upload",
            f"Uploaded file: {original_filename}"
        )

        print("DATABASE SAVE SUCCESSFUL")
        flash("File uploaded successfully to AWS S3!")

    except Exception as error:
        db.session.rollback()

        print("UPLOAD ERROR:", repr(error))
        traceback.print_exc()

        if s3_upload_completed:
            print(
                "WARNING: S3 upload succeeded, "
                "but database saving failed."
            )

        flash("File upload failed. Check the Flask terminal.")

    return redirect(url_for("auth.dashboard"))


# DOWNLOAD FILE
@auth.route("/download/<int:file_id>")
@login_required
def download(file_id):

    stored_file = File.query.filter_by(
        id=file_id,
        user_id=current_user.id
    ).first_or_404()

    try:
        file_data = download_file_from_s3(
            stored_file.s3_key
        )

        log_activity(
            current_user.id,
            "Download",
            f"Downloaded file: {stored_file.filename}"
        )

        return send_file(
            BytesIO(file_data),
            as_attachment=True,
            download_name=stored_file.filename,
            mimetype=stored_file.content_type
        )

    except Exception as error:
        print("DOWNLOAD ERROR:", repr(error))
        traceback.print_exc()

        flash("Unable to download the file.")
        return redirect(url_for("auth.dashboard"))


# GENERATE SHARE LINK
@auth.route("/share/<int:file_id>", methods=["POST"])
@login_required
def share_file(file_id):

    stored_file = File.query.filter_by(
        id=file_id,
        user_id=current_user.id
    ).first_or_404()

    try:
        share_url = generate_share_url(
            stored_file.s3_key,
            expiry_seconds=3600
        )

        log_activity(
            current_user.id,
            "Share",
            f"Generated share link for: {stored_file.filename}"
        )

        return render_template(
            "share_link.html",
            filename=stored_file.filename,
            share_url=share_url,
            expiry_minutes=60
        )

    except Exception as error:
        print("SHARE LINK ERROR:", repr(error))
        traceback.print_exc()

        flash("Unable to generate a sharing link.")
        return redirect(url_for("auth.dashboard"))


# DELETE FILE
@auth.route("/delete/<int:file_id>", methods=["POST"])
@login_required
def delete_file(file_id):

    stored_file = File.query.filter_by(
        id=file_id,
        user_id=current_user.id
    ).first_or_404()

    filename = stored_file.filename

    try:
        delete_file_from_s3(stored_file.s3_key)

        print("S3 FILE DELETED:", filename)

        db.session.delete(stored_file)
        db.session.commit()

        log_activity(
            current_user.id,
            "Delete",
            f"Deleted file: {filename}"
        )

        print("DATABASE RECORD DELETED:", filename)

        flash(f"{filename} deleted successfully!")

    except Exception as error:
        db.session.rollback()

        print("FILE DELETION ERROR:", repr(error))
        traceback.print_exc()

        flash("Unable to delete the file. Please try again.")

    return redirect(url_for("auth.dashboard"))


# LOGOUT - POST METHOD WITH CSRF PROTECTION
@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    user_id = current_user.id

    log_activity(
        user_id,
        "Logout",
        "User logged out"
    )

    logout_user()

    flash("You have been logged out.")

    return redirect(url_for("auth.login"))
