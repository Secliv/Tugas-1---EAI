"""Auth service issuing JWT tokens that comply with TUGAS 1 requirements."""
from datetime import datetime, timedelta
from typing import Dict
import os

from flask import Flask, jsonify, request
import jwt
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# In-memory user store (email/password) for demo purposes
USERS: Dict[str, Dict[str, str]] = {
    "mutnoball@gmail.com": {"password": "pass123", "name": "mutnoball"},
}

JWT_SECRET = os.getenv("JWT_SECRET", "rahasia")
JWT_ALGORITHM = "HS256"
# TUGAS 1: 15 menit expiry
TOKEN_TTL_MINUTES = 15


def generate_token(user_email: str) -> str:
    payload = {
        "sub": user_email,  # unique id (email)
        "email": user_email,
        "exp": datetime.utcnow() + timedelta(minutes=TOKEN_TTL_MINUTES),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


@app.post("/auth/login")
def login():
    credentials = request.get_json(silent=True) or {}
    email = credentials.get("email")
    password = credentials.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = USERS.get(email)
    if not user or user["password"] != password:
        return jsonify({"error": "Invalid credentials"}), 401

    token = generate_token(email)
    return jsonify({"access_token": token}), 200


@app.get("/health")
def health():
    return {"status": "auth service healthy"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
