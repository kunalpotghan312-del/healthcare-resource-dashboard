from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import Resource
from app.utils.decorators import role_required

resource_bp = Blueprint("resources", __name__, url_prefix="/api/resources")


@resource_bp.route("", methods=["GET"])
@jwt_required()
def list_resources():
    dept_id = request.args.get("department_id")
    query = Resource.query
    if dept_id:
        query = query.filter_by(department_id=dept_id)
    resources = query.all()
    return jsonify([r.to_dict() for r in resources]), 200


@resource_bp.route("/<int:resource_id>", methods=["GET"])
@jwt_required()
def get_resource(resource_id):
    resource = Resource.query.get(resource_id)
    if not resource:
        return jsonify({"error": "Resource not found"}), 404
    return jsonify(resource.to_dict()), 200


@resource_bp.route("", methods=["POST"])
@role_required("admin", "manager")
def create_resource():
    data = request.get_json() or {}
    required = ["department_id", "type", "name", "total_capacity"]
    missing = [f for f in required if data.get(f) is None]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    resource = Resource(
        department_id=data["department_id"],
        type=data["type"],
        name=data["name"],
        total_capacity=data["total_capacity"],
        available_capacity=data.get("available_capacity", data["total_capacity"]),
        unit=data.get("unit", "units"),
        threshold_min=data.get("threshold_min", 0),
    )
    db.session.add(resource)
    db.session.commit()
    return jsonify(resource.to_dict()), 201


@resource_bp.route("/<int:resource_id>", methods=["PUT"])
@role_required("admin", "manager")
def update_resource(resource_id):
    resource = Resource.query.get(resource_id)
    if not resource:
        return jsonify({"error": "Resource not found"}), 404

    data = request.get_json() or {}
    for field in ["name", "total_capacity", "available_capacity", "unit", "threshold_min"]:
        if field in data:
            setattr(resource, field, data[field])

    db.session.commit()
    return jsonify(resource.to_dict()), 200


@resource_bp.route("/<int:resource_id>", methods=["DELETE"])
@role_required("admin")
def delete_resource(resource_id):
    resource = Resource.query.get(resource_id)
    if not resource:
        return jsonify({"error": "Resource not found"}), 404
    db.session.delete(resource)
    db.session.commit()
    return jsonify({"message": "Resource deleted"}), 200