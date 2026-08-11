from datetime import datetime
from app.extensions import db


class Patient(db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.Enum("male", "female", "other", name="gender_type"), nullable=False)
    admission_date = db.Column(db.DateTime, default=datetime.utcnow)
    discharge_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.Enum("admitted", "discharged", name="patient_status"),
                        nullable=False, default="admitted")
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=False)
    condition_severity = db.Column(db.Enum("low", "moderate", "critical", name="severity_type"),
                                    nullable=False, default="moderate")

    department = db.relationship("Department", back_populates="patients")
    allocation_requests = db.relationship("AllocationRequest", back_populates="patient")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "admission_date": self.admission_date.isoformat() if self.admission_date else None,
            "discharge_date": self.discharge_date.isoformat() if self.discharge_date else None,
            "status": self.status,
            "department_id": self.department_id,
            "condition_severity": self.condition_severity,
        }