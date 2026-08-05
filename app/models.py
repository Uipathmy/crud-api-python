from __future__ import annotations

import uuid

from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    identifier = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(120), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    address = db.Column(db.String(255), nullable=False)

    def to_dict(self) -> dict[str, object]:
        return {
            "identifier": self.identifier,
            "name": self.name,
            "age": self.age,
            "address": self.address,
        }
