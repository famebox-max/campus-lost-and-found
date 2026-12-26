from flask import Flask, render_template, request, redirect, abort
from datetime import date
from db import get_connection

app = Flask(__name__)

CATEGORIES = ["Bags", "Electronics", "Keys", "Cards and IDs", "Books", "Clothing", "Other"]
PLACES = ["Library", "Main gate", "Cafeteria", "Lecture hall", "Sports field", "Other"]
app.jinja_env.globals.update(CATEGORIES=CATEGORIES, PLACES=PLACES)

@app.route("/")
def home():
   conn = get_connection()
   cursor = conn.cursor(dictionary=True)
   cursor.execute(
       "SELECT id, title, category, date_found, status FROM item "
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

        if not errors:
            connection = get_connection()
            cursor = connection.cursor()
            sql = """
                INSERT INTO item (title, description, category, place, date_found, nickname)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            values = (title, description, category, place, date_found, nickname or None)
            cursor.execute(sql, values)
            connection.commit()
            cursor.close()
            connection.close()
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