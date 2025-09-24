from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]

NEXT_ID = len(POSTS) + 1

@app.route('/api/posts', methods=['GET'])
def get_posts():
    return jsonify(POSTS)

@app.route('/api/posts', methods=['POST'])
def create_post():
    global NEXT_ID

    data = request.get_json()

    if not data or "title" not in data or "content" not in data:
        return jsonify({"error": "Both 'title' and 'content' are required"}), 400

    new_post = {
      "id" : NEXT_ID,
      "title" : data["title"],
      "content" : data["content"]
    }

    POSTS.append(new_post)
    NEXT_ID += 1

    return jsonify(new_post), 201


@app.route('/api/posts/<int:id>', methods=['DELETE'])
def delete_post(id):
    post_to_delete = next((post for post in POSTS if post["id"] == id), None)

    if not post_to_delete:
        return jsonify({"error": f"Post with id {id} not found."}), 404

    POSTS.remove(post_to_delete)

    return jsonify({"message": f"Post with id {id} has been deleted successfully."}), 200

@app.route('/api/posts/<int:id>', methods=['PUT'])
def update_post(id):
    data = request.get_json()

    post_to_update = next((post for post in POSTS if post["id"] == id), None)
    if not post_to_update:
        return jsonify({"error": f"Post with id {id} not found."}), 404

    if "title" in data:
        post_to_update["title"] = data["title"]
    if "content" in data:
        post_to_update["content"] = data["content"]

    return jsonify(post_to_update), 200

@app.route('/api/posts/search', methods=['GET'])
def search_posts():
        title_query = request.args.get("title", "").lower()
        content_query = request.args.get("content", "").lower()

        results = [
            post for post in POSTS
            if (title_query and title_query in post["title"].lower())
               or (content_query and content_query in post["content"].lower())
        ]

        return jsonify(results), 200

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
