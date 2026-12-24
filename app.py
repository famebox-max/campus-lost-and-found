from flask import Flask, render_template, request
from datetime import date

app = Flask(__name__)

CATEGORIES = ["Electronics", "Books", "Clothing", "ID or cards", "Keys", "Other"]
PLACES = ["Library", "Classroom", "Cafeteria", "Sports area", "Game Hall", "Other"]

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/post", methods=["GET", "POST"])
def post_item():
    today = date.today().isoformat()
    errors = []
    message = ""

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "")
        place = request.form.get("place", "")
        date_found = request.form.get("date_found", "")
        nickname = request.form.get("nickname", "").strip()
        

        if not title:
            errors.append("Title is required.")

        if not description:
            errors.append("Description is required.")

        if category not in CATEGORIES:
            errors.append("Please choose a category from the list.")

        if place not in PLACES:
            errors.append("Please choose a place from the list.")

        try:
            if date.fromisoformat(date_found) > date.today():
                errors.append("The date cannot be in the future.")
        except ValueError:
            errors.append("Please enter a valid date.")

        if not errors:
            message = "Your details are valid. Nothing has been saved yet."

    return render_template("post.html", categories=CATEGORIES, places=PLACES, today=today, errors=errors, message=message)

@app.route("/items/<int:item_id>")
def item_page(item_id):
    return "Item page"
