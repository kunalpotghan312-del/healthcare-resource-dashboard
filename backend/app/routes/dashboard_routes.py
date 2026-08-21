from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func

from app.extensions import db
from app.models import Resource, Department, AllocationRequest, Alert, Patient
from app.ml.demand_predictor import predict_next_utilization

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("/summary", methods=["GET"])
@jwt_required()
def summary():
    total_patients_admitted = Patient.query.filter_by(status="admitted").count()
    total_resources = Resource.query.count()
    pending_requests = AllocationRequest.query.filter_by(status="pending").count()
    active_alerts = Alert.query.filter_by(resolved=False).count()

    return jsonify({
        "patients_admitted": total_patients_admitted,
        "total_resources": total_resources,
        "pending_allocation_requests": pending_requests,
        "active_alerts": active_alerts,
    }), 200


@dashboard_bp.route("/utilization", methods=["GET"])
@jwt_required()
def utilization_by_department():
    departments = Department.query.all()
    result = []
    for dept in departments:
        resources = Resource.query.filter_by(department_id=dept.id).all()
        if not resources:
            continue
        avg_util = sum(r.utilization_pct for r in resources) / len(resources)
        result.append({
            "department_id": dept.id,
            "department_name": dept.name,
            "avg_utilization_pct": round(avg_util, 2),
            "resource_count": len(resources),
        })
    return jsonify(result), 200


@dashboard_bp.route("/utilization/resources", methods=["GET"])
@jwt_required()
def utilization_by_resource():
    resources = Resource.query.all()
    return jsonify([r.to_dict() for r in resources]), 200


@dashboard_bp.route("/allocations/status-counts", methods=["GET"])
@jwt_required()
def allocation_status_counts():
    rows = (
        db.session.query(AllocationRequest.status, func.count(AllocationRequest.id))
        .group_by(AllocationRequest.status)
        .all()
    )
    counts = {status: count for status, count in rows}
    for s in ["pending", "approved", "rejected", "fulfilled"]:
        counts.setdefault(s, 0)
    return jsonify(counts), 200


@dashboard_bp.route("/alerts", methods=["GET"])
@jwt_required()
def alerts():
    active = Alert.query.filter_by(resolved=False).order_by(Alert.created_at.desc()).all()
    return jsonify([a.to_dict() for a in active]), 200


@dashboard_bp.route("/predict/<int:resource_id>", methods=["GET"])
@jwt_required()
def predict(resource_id):
    resource = Resource.query.get(resource_id)
    if not resource:
        return jsonify({"error": "Resource not found"}), 404
    result = predict_next_utilization(resource_id)
    return jsonify(result), 200