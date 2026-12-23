from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Home page"

@app.route("/post", methods=["GET", "POST"])
def post_item():
    return "Post page"

@app.route("/items/<int:item_id>")
def item_page(item_id):
    return "Item page"
