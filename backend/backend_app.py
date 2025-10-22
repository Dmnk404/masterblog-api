from datetime import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_swagger_ui import get_swaggerui_blueprint
import json
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# === Configuration ===
DATA_FILE = "posts.json"  # Persistent storage file

# === Swagger UI setup ===
SWAGGER_URL = "/api/docs"
API_URL = "/static/masterblog.json"

swagger_ui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={'app_name': "Masterblog API"}
)
app.register_blueprint(swagger_ui_blueprint, url_prefix=SWAGGER_URL)


# === Helper functions for JSON persistence ===
def load_posts():
    """
    Load all blog posts from the JSON file.
    Returns an empty list if the file does not exist or contains invalid JSON.
    """
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []


def save_posts(posts):
    """
    Save all blog posts to the JSON file.
    """
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, indent=4, ensure_ascii=False)


# === API Routes ===

@app.route('/api/posts', methods=['GET'])
def get_posts():
    """
    Retrieve all blog posts.
    Optionally supports sorting by title, content, author, or date.

    Query Parameters:
    - sort: (optional) Field to sort by ['title', 'content', 'author', 'date']
    - direction: (optional) Sort direction ['asc', 'desc']
    """
    posts = load_posts()
    sort_field = request.args.get("sort")
    direction = request.args.get("direction", "asc").lower()

    valid_fields = ["title", "content", "author", "date"]
    if sort_field and sort_field not in valid_fields:
        return jsonify({"error": f"Invalid sort field. Must be one of {valid_fields}."}), 400
    if direction not in ["asc", "desc"]:
        return jsonify({"error": "Invalid sort direction. Must be 'asc' or 'desc'."}), 400

    if sort_field:
        posts.sort(
            key=lambda p: p[sort_field].lower() if isinstance(p[sort_field], str) else p[sort_field],
            reverse=(direction == "desc")
        )

    return jsonify(posts), 200


@app.route('/api/posts', methods=['POST'])
def create_post():
    """
    Create a new blog post and save it to the JSON file.

    Expected JSON Body:
    {
        "title": "string",
        "content": "string",
        "author": "string",
        "date": "YYYY-MM-DD" (optional, defaults to today)
    }
    """
    data = request.get_json()
    if not data or "title" not in data or "content" not in data:
        return jsonify({"error": "Fields 'title' and 'content' are required"}), 400

    posts = load_posts()
    next_id = max([p["id"] for p in posts], default=0) + 1

    new_post = {
        "id": next_id,
        "title": data["title"],
        "content": data["content"],
        "author": data.get("author", "Anonymous"),  # Default author if not provided
        "date": data.get("date", datetime.now().strftime("%Y-%m-%d"))
    }

    posts.append(new_post)
    save_posts(posts)
    return jsonify(new_post), 201

@app.route('/api/posts/<int:id>', methods=['GET'])
def get_post_by_id(id):
    """
    Retrieve a single blog post by its ID.
    """
    posts = load_posts()
    post = next((p for p in posts if p["id"] == id), None)
    if post:
        return jsonify(post), 200
    return jsonify({"error": "Post not found"}), 404


@app.route('/api/posts/<int:id>', methods=['PUT'])
def update_post(id):
    """
    Update an existing blog post by its ID.

    Expected JSON Body:
    {
        "title": "string",
        "content": "string",
        "author": "string",
        "date": "YYYY-MM-DD"
    }
    """
    data = request.get_json()
    posts = load_posts()

    for post in posts:
        if post["id"] == id:
            post["title"] = data.get("title", post["title"])
            post["content"] = data.get("content", post["content"])
            post["author"] = data.get("author", post["author"])
            post["date"] = data.get("date", post["date"])
            save_posts(posts)
            return jsonify(post), 200

    return jsonify({"error": "Post not found"}), 404


@app.route('/api/posts/<int:id>', methods=['DELETE'])
def delete_post(id):
    """
    Delete a blog post by its ID.
    """
    posts = load_posts()
    updated_posts = [p for p in posts if p["id"] != id]

    if len(updated_posts) == len(posts):
        return jsonify({"error": "Post not found"}), 404

    save_posts(updated_posts)
    return jsonify({"message": f"Post {id} deleted successfully"}), 200


@app.route('/api/posts/search', methods=['GET'])
def search_posts():
    """
    Search for blog posts by title, content, author, or date.

    Query Parameters:
    - title: (optional) Search term for the title field
    - content: (optional) Search term for the content field
    - author: (optional) Search term for the author field
    - date: (optional) Search term for the date field

    Returns all posts that contain the given term(s).
    """
    posts = load_posts()

    title_query = request.args.get("title", "").lower()
    content_query = request.args.get("content", "").lower()
    author_query = request.args.get("author", "").lower()
    date_query = request.args.get("date", "").lower()

    results = [
        post for post in posts
        if (title_query and title_query in post["title"].lower())
        or (content_query and content_query in post["content"].lower())
        or (author_query and author_query in post["author"].lower())
        or (date_query and date_query in post["date"].lower())
    ]

    return jsonify(results), 200


# === Run the Server ===
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
