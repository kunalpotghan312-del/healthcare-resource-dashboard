from datetime import datetime
from app.extensions import db


class Resource(db.Model):
    __tablename__ = "resources"

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=False)
    type = db.Column(db.Enum("bed", "staff", "equipment", "ambulance", name="resource_type"),
                      nullable=False)
    name = db.Column(db.String(120), nullable=False)
    total_capacity = db.Column(db.Integer, nullable=False, default=0)
    available_capacity = db.Column(db.Integer, nullable=False, default=0)
    unit = db.Column(db.String(30), default="units")
    threshold_min = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    department = db.relationship("Department", back_populates="resources")
    allocation_requests = db.relationship("AllocationRequest", back_populates="resource")
    utilization_logs = db.relationship("UtilizationLog", back_populates="resource")

    @property
    def used_capacity(self):
        return self.total_capacity - self.available_capacity

    @property
    def utilization_pct(self):
        if self.total_capacity == 0:
            return 0.0
        return round((self.used_capacity / self.total_capacity) * 100, 2)

    def to_dict(self):
        return {
            "id": self.id,
            "department_id": self.department_id,
            "type": self.type,
            "name": self.name,
            "total_capacity": self.total_capacity,
            "available_capacity": self.available_capacity,
            "used_capacity": self.used_capacity,
            "utilization_pct": self.utilization_pct,
            "unit": self.unit,
            "threshold_min": self.threshold_min,
        }