"""WSGI application for the FirstStep job feed.

Local development: python -m jobfeed.api
Production: gunicorn jobfeed.api:application
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from .feed import load, search

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "jobs.json"
INDEX_FILE = ROOT / "index.html"


def _respond(start_response, status, body, content_type):
    payload = body if isinstance(body, bytes) else body.encode("utf-8")
    start_response(status, [
        ("Content-Type", content_type),
        ("Content-Length", str(len(payload))),
        ("Cache-Control", "no-store"),
    ])
    return [payload]


def application(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    method = environ.get("REQUEST_METHOD", "GET").upper()

    if method != "GET":
        return _respond(start_response, "405 Method Not Allowed", json.dumps({"error": "Method not allowed"}), "application/json; charset=utf-8")

    if path == "/" or path == "/index.html":
        try:
            return _respond(start_response, "200 OK", INDEX_FILE.read_bytes(), "text/html; charset=utf-8")
        except OSError:
            return _respond(start_response, "500 Internal Server Error", json.dumps({"error": "Frontend unavailable"}), "application/json; charset=utf-8")

    if path == "/jobs":
        params = parse_qs(environ.get("QUERY_STRING", ""))
        city = params.get("city", [None])[0]
        role = params.get("q", [None])[0]
        fresher_value = params.get("fresher_only", ["true"])[0].casefold()
        fresher_only = fresher_value not in {"0", "false", "no"}
        jobs = search(load(DATA_FILE), city=city, role_contains=role, fresher_only=fresher_only)
        return _respond(start_response, "200 OK", json.dumps(jobs, ensure_ascii=False), "application/json; charset=utf-8")

    return _respond(start_response, "404 Not Found", json.dumps({"error": "Not found"}), "application/json; charset=utf-8")


if __name__ == "__main__":
    print("Job feed listening at http://127.0.0.1:8000")
    with make_server("127.0.0.1", 8000, application) as server:
        server.serve_forever()
