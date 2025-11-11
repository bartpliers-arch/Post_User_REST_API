from flask import Flask, jsonify, request
from models.models import User, Post
from db import db
from flask_migrate import Migrate
import re


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+mysqlconnector://root:Bart@localhost:3306/schemas_rest_api"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

migrate = Migrate(app, db)
db.init_app(app)

def is_valid_email(email):
    return "@" in email and "." in email

def is_valid_password(password):
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    return True

def validate_user_data(data):
    required_fields = ["username", "email", "password"]
    missing = [field for field in required_fields if field not in data or not data[field]]

    if missing:
        return jsonify({
            "message": "Missing required fields",
            "missing": missing
        }), 400

    if not is_valid_email(data["email"]):
        return jsonify({"message": "Invalid email format"}), 400

    if not is_valid_password(data["password"]):
        return jsonify({"message": "Invalid password format"}), 400

    return None

def validate_post_data(data):
    required_fields = ["title", "content"]
    missing = [post for post in required_fields if post not in data or not data[post]]
    if missing:
        return jsonify({
            "message": "Missing required fields",
            "missing": missing
        })
    return None

@app.route("/user/<int:user_id>/", methods=["GET"])
def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"message": "no users found"}), 404
    return jsonify(user.to_dict())


@app.route("/users/", methods=["GET"])
def get_users():
    users = User.query.all()

    if not users:
        return jsonify({"message": "no users found"}), 404

    return jsonify([user.to_dict() for user in users])


@app.route("/user/", methods=["POST"])
def create_user():
    data = request.get_json()

    validation = validate_user_data(data)
    if validation:
        return validation

    user = User(
        username=data["username"],
        email=data["email"],
        password=data["password"])

    db.session.add(user)
    db.session.commit()

    return jsonify(user.to_dict()), 201


@app.route("/user/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    data = request.get_json()

    validation = validate_user_data(data)
    if validation:
        return validation

    user = User.query.get(user_id)
    if not user:
        return jsonify({"message": "no users found"}), 404

    user.username = data["username"]
    user.email = data["email"]
    user.password = data["password"]

    db.session.commit()

    return jsonify(user.to_dict()), 200


@app.route("/user/<int:user_id>", methods=["PATCH"])
def patch_user(user_id):
    data = request.get_json()
    user = User.query.get(user_id)

    if not user:
        return jsonify({"message": "no users found"}), 404

    if "username" in data:
        user.username = data["username"]
    if "email" in data:
        user.email = data["email"]
    if "password" in data:
        user.password = data["password"]

        db.session.commit()

    return jsonify(user.to_dict()), 200


@app.route("/user/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"message": "no users found"}), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": f"{user_id} deleted"}), 200


@app.route("/posts/", methods=["GET"])
def get_posts():
    posts = Post.query.all()

    return jsonify([post.to_dict() for post in posts])


@app.route("/post/<int:post_id>/", methods=["GET"])
def get_post(post_id):
    post = Post.query.get(post_id)

    if not post:
        return jsonify({"message": "no post found"}), 404

    return jsonify({
        "id": post.id,
        "title": post.title,
        "content": post.content,
        "user": post.user.to_dict()
    }), 200


@app.route("/post/", methods=["POST"])
def create_post():
    data = request.get_json()

    validation = validate_post_data(data)
    if validation:
        return validation

    post = Post(
        title=data["title"],
        content=data["content"])


    db.session.add(post)
    db.session.commit()

    return jsonify(post.to_dict()), 201


@app.route("/post/<int:post_id>", methods=["PUT"])
def update_post(post_id):
    data = request.get_json()

    validation = validate_post_data(data)
    if validation:
        return validation

    post = Post.query.get(post_id)
    if not post:
        return jsonify({"message": "no post found"}), 404

    post.title = data["title"]
    post.content = data["content"]

    db.session.commit()

    return jsonify(post.to_dict()), 200


@app.route("/post/<int:post_id>", methods=["PATCH"])
def patch_post(post_id):
    data = request.get_json()
    post = Post.query.get(post_id)

    if not post:
        return jsonify({"message": f"no {post_id} found"}), 404

    if "title" in data:
        post.title = data["title"]
    if "content" in data:
        post.content = data["content"]

    db.session.commit()

    return jsonify(post.to_dict()), 200


@app.route("/post/<int:post_id>", methods=["DELETE"])
def delete_post(post_id):
    post = Post.query.get(post_id)
    if not post:
        return jsonify({"message": f"no {post_id} found"}), 404
    db.session.delete(post)
    db.session.commit()
    return jsonify({"message": f"{post_id} deleted"}), 200


@app.route("/user/<int:user_id>/posts/", methods=["GET"])
def get_user_posts(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"message": "no users found"}), 404

    return jsonify([post.to_dict() for post in user.posts])


if __name__ == "__main__":
    app.run(debug=True)
