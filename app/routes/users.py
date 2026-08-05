from __future__ import annotations

import uuid

from flask import Blueprint, jsonify, request

from app.errors import error_response
from app.extensions import db
from app.models import User
from app.validation import validate_create_or_put_payload, validate_patch_payload

users_bp = Blueprint("users", __name__)


def _request_json():
    if not request.is_json:
        return None, "Request body must be JSON."

    payload = request.get_json(silent=True)
    if payload is None:
        return None, "Request body must be valid JSON."

    return payload, None


def _get_user_or_404(identifier: str) -> User | None:
    try:
        user_identifier = str(uuid.UUID(identifier))
    except ValueError:
        return None

    return db.session.get(User, user_identifier)


@users_bp.get("/users")
def list_users():
    query = User.query.order_by(User.name.asc())
    total = query.count()

    limit = request.args.get("limit", type=int)
    offset = request.args.get("offset", type=int)

    if limit is not None and limit < 0:
        return error_response("'limit' must be a non-negative integer.")
    if offset is not None and offset < 0:
        return error_response("'offset' must be a non-negative integer.")

    if limit is not None:
        query = query.limit(limit)
    if offset is not None:
        query = query.offset(offset)

    users = query.all()
    return jsonify({
        "count": total,
        "users": [user.to_dict() for user in users],
    }), 200


@users_bp.post("/users")
def create_user():
    payload, json_error = _request_json()
    if json_error:
        return error_response(json_error)

    validated, validation_error = validate_create_or_put_payload(payload)
    if validation_error:
        return error_response(validation_error)

    user = User(**validated)
    db.session.add(user)
    db.session.commit()

    return jsonify(user.to_dict()), 201


@users_bp.get("/users/<identifier>")
def get_user(identifier: str):
    user = _get_user_or_404(identifier)
    if user is None:
        return error_response("User not found.", 404)

    return jsonify(user.to_dict()), 200


@users_bp.put("/users/<identifier>")
def replace_user(identifier: str):
    user = _get_user_or_404(identifier)
    if user is None:
        return error_response("User not found.", 404)

    payload, json_error = _request_json()
    if json_error:
        return error_response(json_error)

    validated, validation_error = validate_create_or_put_payload(payload)
    if validation_error:
        return error_response(validation_error)

    user.name = validated["name"]
    user.age = validated["age"]
    user.address = validated["address"]
    db.session.commit()

    return jsonify(user.to_dict()), 200


@users_bp.patch("/users/<identifier>")
def update_user(identifier: str):
    user = _get_user_or_404(identifier)
    if user is None:
        return error_response("User not found.", 404)

    payload, json_error = _request_json()
    if json_error:
        return error_response(json_error)

    validated, validation_error = validate_patch_payload(payload)
    if validation_error:
        return error_response(validation_error)

    for field, value in validated.items():
        setattr(user, field, value)
    db.session.commit()

    return jsonify(user.to_dict()), 200


@users_bp.delete("/users/<identifier>")
def delete_user(identifier: str):
    user = _get_user_or_404(identifier)
    if user is None:
        return error_response("User not found.", 404)

    db.session.delete(user)
    db.session.commit()

    return jsonify({"status": "deleted"}), 200
