import os
from flask import Flask, render_template, request, redirect, send_from_directory, abort, session, flash
from werkzeug.security import check_password_hash
from flask_wtf.csrf import CSRFProtect
from helpers import admin_required, valid_contact, too_many, forget
from datetime import date
from db import get_connection
from photos import save_photo

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
csrf = CSRFProtect(app)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024

CATEGORIES = ["Bags", "Electronics", "Keys", "Cards and IDs", "Books", "Clothing", "Other"]
PLACES = ["Library", "Main gate", "Cafeteria", "Lecture hall", "Sports field", "Other"]
app.jinja_env.globals.update(CATEGORIES=CATEGORIES, PLACES=PLACES)


@app.route("/")
def home():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, title, category, date_found, status, photo_filename FROM item "
        "WHERE status = 'Found' ORDER BY created_at DESC, id DESC"
    )
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("home.html", items=items)


@app.route("/post", methods=["GET", "POST"])
def post_item():
    today = date.today().isoformat()
    errors = []

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "")
        place = request.form.get("place", "")
        date_found = request.form.get("date_found", "")
        nickname = request.form.get("nickname", "").strip()

        if not title:
            errors.append("Please enter a title.")
        if len(title) > 100:
            errors.append("Title must be 100 characters or fewer.")

        if not description:
            errors.append("Please enter a description.")
        if len(description) > 500:
            errors.append("Description must be 500 characters or fewer.")

        if len(nickname) > 50:
            errors.append("Nickname must be 50 characters or fewer.")

        if category not in CATEGORIES:
            errors.append("Please choose a category.")

        if place not in PLACES:
            errors.append("Please choose a place.")

        try:
            if date.fromisoformat(date_found) > date.today():
                errors.append("The date cannot be in the future.")
        except ValueError:
            errors.append("Please enter the date.")

        if not errors and too_many("post"):
            errors.append("Too many posts. Please wait a few minutes.")

        photo_filename = None
        if not errors:
            photo_filename, photo_error = save_photo(request.files.get("photo"))
            if photo_error:
                errors.append(photo_error)

        if not errors:
            connection = get_connection()
            cursor = connection.cursor()
            sql = """
                INSERT INTO item (title, description, category, place, date_found, nickname, photo_filename)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            values = (title, description, category, place, date_found, nickname or None, photo_filename)
            cursor.execute(sql, values)
            connection.commit()
            cursor.close()
            connection.close()
            flash("Your post was saved.")
            return redirect("/")

    return render_template("post.html", today=today, errors=errors)


@app.route("/items/<int:item_id>")
def item_page(item_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, title, description, place, date_found, nickname, photo_filename, status "
        "FROM item WHERE id = %s",
        (item_id,)
    )
    item = cursor.fetchone()
    cursor.close()
    conn.close()
    if item is None:
        abort(404)
    return render_template("item.html", item=item)


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    folder = os.path.join(app.root_path, "uploads")
    return send_from_directory(folder, filename)


@app.errorhandler(413)
def file_too_big(error):
    return render_template(
        "post.html",
        today=date.today().isoformat(),
        errors=["The file is too big. The maximum is 5 MB."],
        request={"form": {}},
    ), 413

# ----- TASK 16 -----
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            error = "Please enter your username and password."
        elif too_many("login", 5, 5):
            error = "Too many tries. Wait 5 minutes and try again."
        elif (username == os.getenv("ADMIN_USERNAME")
              and check_password_hash(os.getenv("ADMIN_PASSWORD_HASH", ""), password)):
            session.clear()
            session["admin"] = True
            forget("login")
            return redirect("/admin/claims")
        else:
            error = "Wrong username or password."
    return render_template("login.html", error=error)


# ----- TASK 16 (sign out) -----
@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    return redirect("/")


# ----- TASK 17 -----
@app.route("/report", methods=["GET", "POST"])
def report_lost():
    return "Coming soon"


# ----- TASK 19 -----
@app.route("/items/<int:item_id>/claim", methods=["GET", "POST"])
def claim_item(item_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, title, status FROM item WHERE id = %s", (item_id,))
    item = cursor.fetchone()
    errors = []
    saved = False

    if item and item["status"] == "Found" and request.method == "POST":
        proof = request.form.get("proof", "").strip()
        contact = request.form.get("contact", "").strip()

        if len(proof) < 10 or len(proof) > 500:
            errors.append("Proof must be 10 to 500 characters.")
        if not valid_contact(contact):
            errors.append("Enter an email address or a phone number (8 to 17 digits).")
        if not errors and too_many("claim"):
            errors.append("Too many claims. Please wait a few minutes.")

        if not errors:
            cursor.execute(
                "INSERT INTO claim (item_id, proof, contact) VALUES (%s, %s, %s)",
                (item_id, proof, contact)
            )
            conn.commit()
            saved = True

    cursor.close()
    conn.close()

    if item is None or item["status"] != "Found":
        abort(404)
    if saved:
        flash("Claim sent")
        return redirect(f"/items/{item_id}")
    return render_template("claim.html", item=item, errors=errors)


@app.errorhandler(404)
def not_available(error):
    return render_template("not_available.html"), 404


# ----- TASK 20 -----
@app.route("/admin/claims")
@admin_required
def claims_review():
    return "Coming soon"


# ----- TASK 20 (decide) -----
@app.route("/admin/claims/<int:claim_id>/<decision>", methods=["POST"])
@admin_required
def decide_claim(claim_id, decision):
    return "Coming soon"


# ----- TASK 21 -----
@app.route("/admin/items")
@admin_required
def manage_items():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT i.id, i.title, i.status, i.date_found, i.contact, i.returned_at, "
        "EXISTS (SELECT 1 FROM claim c WHERE c.item_id = i.id AND c.decision = 'Approved') AS approved "
        "FROM item i ORDER BY i.created_at DESC, i.id DESC"
    )
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("manage.html", items=items)


# ----- TASK 22 -----
@app.route("/admin/items/<int:item_id>/returned", methods=["POST"])
@admin_required
def mark_returned(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE item SET status = 'Returned', returned_at = NOW() "
        "WHERE id = %s AND status <> 'Returned'",
        (item_id,)
    )
    cursor.execute(
        "UPDATE claim SET decision = 'Rejected', decided_at = NOW() "
        "WHERE item_id = %s AND decision = 'Pending'",
        (item_id,)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return redirect("/admin/items")


# ----- TASK 28 -----
@app.route("/admin/items/<int:item_id>/remove", methods=["GET", "POST"])
@admin_required
def remove_post(item_id):
    return "Coming soon"
