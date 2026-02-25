"""
Standard JSON response helpers.
"""
from flask import jsonify


def success(data=None, message="Success", status=200):
    payload = {"ok": True, "message": message}
    if data is not None:
        payload["data"] = data
    return jsonify(payload), status


def error(message="An error occurred", status=400, details=None):
    payload = {"ok": False, "message": message}
    if details:
        payload["details"] = details
    return jsonify(payload), status
