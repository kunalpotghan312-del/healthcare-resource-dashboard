from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.ml.demand_predictor import predict_next_utilization
from app.models import Resource

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("/predict/<int:resource_id>", methods=["GET"])
@jwt_required()
def predict(resource_id):
    resource = Resource.query.get(resource_id)
    if not resource:
        return jsonify({"error": "Resource not found"}), 404
    result = predict_next_utilization(resource_id)
    return jsonify(result), 200