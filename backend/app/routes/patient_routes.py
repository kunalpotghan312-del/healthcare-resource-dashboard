from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import Patient
from app.utils.decorators import role_required

patient_bp = Blueprint("patients", __name__, url_prefix="/api/patients")


@patient_bp.route("", methods=["GET"])
@jwt_required()
def list_patients():
    dept_id = request.args.get("department_id")
    status = request.args.get("status")
    query = Patient.query
    if dept_id:
        query = query.filter_by(department_id=dept_id)
    if status:
        query = query.filter_by(status=status)
    patients = query.all()
    return jsonify([p.to_dict() for p in patients]), 200


@patient_bp.route("/<int:patient_id>", methods=["GET"])
@jwt_required()
def get_patient(patient_id):
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({"error": "Patient not found"}), 404
    return jsonify(patient.to_dict()), 200


@patient_bp.route("", methods=["POST"])
@role_required("admin", "manager", "staff")
def create_patient():
    data = request.get_json() or {}
    required = ["name", "age", "gender", "department_id"]
    missing = [f for f in required if data.get(f) is None]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    patient = Patient(
        name=data["name"],
        age=data["age"],
        gender=data["gender"],
        department_id=data["department_id"],
        condition_severity=data.get("condition_severity", "moderate"),
    )
    db.session.add(patient)
    db.session.commit()
    return jsonify(patient.to_dict()), 201


@patient_bp.route("/<int:patient_id>", methods=["PUT"])
@role_required("admin", "manager", "staff")
def update_patient(patient_id):
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    data = request.get_json() or {}
    for field in ["name", "age", "gender", "condition_severity", "department_id"]:
        if field in data:
            setattr(patient, field, data[field])

    db.session.commit()
    return jsonify(patient.to_dict()), 200


@patient_bp.route("/<int:patient_id>/discharge", methods=["PATCH"])
@role_required("admin", "manager")
def discharge_patient(patient_id):
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({"error": "Patient not found"}), 404
    if patient.status == "discharged":
        return jsonify({"error": "Patient already discharged"}), 400

    patient.status = "discharged"
    patient.discharge_date = datetime.utcnow()
    db.session.commit()
    return jsonify(patient.to_dict()), 200