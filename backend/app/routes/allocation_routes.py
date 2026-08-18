from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models import AllocationRequest
from app.utils.decorators import role_required
from app.utils.exceptions import BusinessValidationError
from app.services import allocation_service

allocation_bp = Blueprint("allocations", __name__, url_prefix="/api/allocations")


@allocation_bp.route("", methods=["GET"])
@jwt_required()
def list_allocations():
    """View allocations, optionally filtered by status (?status=pending)."""
    status = request.args.get("status")
    query = AllocationRequest.query
    if status:
        query = query.filter_by(status=status)
    requests = query.order_by(AllocationRequest.requested_at.desc()).all()
    return jsonify([r.to_dict() for r in requests]), 200


@allocation_bp.route("/<int:request_id>", methods=["GET"])
@jwt_required()
def get_allocation(request_id):
    """View a single allocation request by id."""
    req = AllocationRequest.query.get(request_id)
    if not req:
        return jsonify({"error": "Allocation request not found"}), 404
    return jsonify(req.to_dict()), 200


@allocation_bp.route("", methods=["POST"])
@role_required("admin", "manager", "staff")
def create_allocation():
    """Create a new allocation request. Delegates all validation to allocation_service."""
    data = request.get_json() or {}
    required = ["patient_id", "resource_id", "quantity"]
    missing = [f for f in required if data.get(f) is None]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    user_id = get_jwt_identity()
    try:
        req = allocation_service.create_allocation_request(
            patient_id=data["patient_id"],
            resource_id=data["resource_id"],
            requested_by=user_id,
            quantity=data["quantity"],
            justification=data.get("justification"),
        )
        return jsonify(req.to_dict()), 201
    except BusinessValidationError as e:
        return jsonify({"error": e.message}), e.status_code


@allocation_bp.route("/<int:request_id>/approve", methods=["PATCH"])
@role_required("admin", "manager")
def approve(request_id):
    user_id = get_jwt_identity()
    notes = (request.get_json(silent=True) or {}).get("decision_notes")
    try:
        req = allocation_service.approve_allocation(request_id, user_id, notes)
        return jsonify(req.to_dict()), 200
    except BusinessValidationError as e:
        return jsonify({"error": e.message}), e.status_code


@allocation_bp.route("/<int:request_id>/reject", methods=["PATCH"])
@role_required("admin", "manager")
def reject(request_id):
    user_id = get_jwt_identity()
    notes = (request.get_json(silent=True) or {}).get("decision_notes")
    try:
        req = allocation_service.reject_allocation(request_id, user_id, notes)
        return jsonify(req.to_dict()), 200
    except BusinessValidationError as e:
        return jsonify({"error": e.message}), e.status_code


@allocation_bp.route("/<int:request_id>/release", methods=["PATCH"])
@role_required("admin", "manager")
def release(request_id):
    """Release an approved allocation, restoring resource capacity."""
    try:
        req = allocation_service.release_allocation(request_id)
        return jsonify(req.to_dict()), 200
    except BusinessValidationError as e:
        return jsonify({"error": e.message}), e.status_code