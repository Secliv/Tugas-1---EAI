"""Marketplace API that provides public items and protected profile update with JWT."""
from functools import wraps
from typing import Dict, List
import os

from flask import Flask, jsonify, g, request
import jwt
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET", "rahasia")
JWT_ALGORITHM = "HS256"

ITEMS: List[Dict] = [
    {"id": 1, "name": "Keyboard Mechanical", "price": 550000},
    {"id": 2, "name": "Mouse Wireless", "price": 175000},
    {"id": 3, "name": "Monitor 24\"", "price": 1850000},
]

app = Flask(__name__)


def require_jwt(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        token = auth_header.split(" ", 1)[1]

        try:
            claims: Dict[str, str] = jwt.decode(
                token, JWT_SECRET, algorithms=[JWT_ALGORITHM]
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        g.user = claims
        return fn(*args, **kwargs)

    return wrapper


@app.get("/items")
def list_items():
    return jsonify({"items": ITEMS}), 200


@app.put("/profile")
@require_jwt
def update_profile():
    body = request.get_json(silent=True) or {}
    name = body.get("name")
    email = body.get("email")
    # minimal validation: at least one field provided
    if name is None and email is None:
        return jsonify({"error": "At least one field (name/email) is required"}), 400

    profile = {"name": name or g.user.get("email"), "email": email or g.user.get("email")}
    return jsonify({"message": "Profile updated", "profile": profile}), 200


@app.get("/health")
def health():
    return {"status": "course service healthy"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
