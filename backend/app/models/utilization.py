from datetime import datetime
from app.extensions import db


class UtilizationLog(db.Model):
    __tablename__ = "utilization_logs"

    id = db.Column(db.Integer, primary_key=True)
    resource_id = db.Column(db.Integer, db.ForeignKey("resources.id"), nullable=False)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    used_capacity = db.Column(db.Integer, nullable=False)
    total_capacity = db.Column(db.Integer, nullable=False)
    utilization_pct = db.Column(db.Float, nullable=False)

    resource = db.relationship("Resource", back_populates="utilization_logs")

    def to_dict(self):
        return {
            "id": self.id,
            "resource_id": self.resource_id,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
            "used_capacity": self.used_capacity,
            "total_capacity": self.total_capacity,
            "utilization_pct": self.utilization_pct,
        }


class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    resource_id = db.Column(db.Integer, db.ForeignKey("resources.id"), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    severity = db.Column(db.Enum("info", "warning", "critical", name="alert_severity"),
                          nullable=False, default="warning")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved = db.Column(db.Boolean, default=False)

    resource = db.relationship("Resource")

    def to_dict(self):
        return {
            "id": self.id,
            "resource_id": self.resource_id,
            "message": self.message,
            "severity": self.severity,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "resolved": self.resolved,
        }