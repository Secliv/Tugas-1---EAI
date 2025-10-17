"""Simple frontend for demonstrating JWT microservices interaction."""
from typing import Dict, Tuple

import requests
from flask import Flask, jsonify, render_template, request

AUTH_SERVICE_URL = "http://localhost:5001"
COURSE_SERVICE_URL = "http://localhost:5002"

app = Flask(__name__)


@app.get("/")
def index():
    """Render the teaching demo page."""
    return render_template("index.html")


def proxy_request(method: str, url: str, **kwargs) -> Tuple[Dict, int]:
    """Call downstream service and normalize the response for the UI."""
    try:
        response = requests.request(method, url, timeout=5, **kwargs)
    except requests.RequestException as exc:  # pragma: no cover - network failure branch
        return {"message": "Layanan tidak dapat dihubungi", "detail": str(exc)}, 502

    try:
        data = response.json()
    except ValueError:
        data = {"message": response.text}
    return data, response.status_code


@app.post("/api/login")
def login():
    payload = request.get_json(silent=True) or {}
    data, status = proxy_request("POST", f"{AUTH_SERVICE_URL}/login", json=payload)
    return jsonify(data), status


@app.get("/api/courses")
def courses():
    headers = {}
    auth_header = request.headers.get("Authorization")
    if auth_header:
        headers["Authorization"] = auth_header
    data, status = proxy_request("GET", f"{COURSE_SERVICE_URL}/courses", headers=headers)
    return jsonify(data), status


@app.get("/health")
def health():
    return {"status": "frontend service healthy"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=True)
