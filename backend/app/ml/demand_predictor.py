"""
Simple linear-trend demand predictor per resource, trained on utilization_logs.
Not production-grade — designed to be explainable for the assignment's
'model documentation' requirement.
"""
import numpy as np
from sklearn.linear_model import LinearRegression
from app.models import UtilizationLog


def predict_next_utilization(resource_id, steps_ahead=1):
    logs = (
        UtilizationLog.query.filter_by(resource_id=resource_id)
        .order_by(UtilizationLog.recorded_at.asc())
        .all()
    )
    if len(logs) < 3:
        return {"error": "Not enough historical data to predict (need at least 3 records)"}

    X = np.arange(len(logs)).reshape(-1, 1)
    y = np.array([log.utilization_pct for log in logs])

    model = LinearRegression()
    model.fit(X, y)

    future_index = np.array([[len(logs) + steps_ahead - 1]])
    prediction = model.predict(future_index)[0]
    prediction = max(0.0, min(100.0, round(prediction, 2)))

    return {
        "resource_id": resource_id,
        "data_points_used": len(logs),
        "predicted_utilization_pct": prediction,
        "trend": "increasing" if model.coef_[0] > 0 else "decreasing",
    }