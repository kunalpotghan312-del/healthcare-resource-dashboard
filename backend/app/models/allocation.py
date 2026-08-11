from datetime import datetime
from app.extensions import db


class AllocationRequest(db.Model):
    __tablename__ = "allocation_requests"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey("resources.id"), nullable=False)
    requested_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(
        db.Enum("pending", "approved", "rejected", "fulfilled", name="allocation_status"),
        nullable=False, default="pending"
    )
    justification = db.Column(db.Text, nullable=True)
    requested_at = db.Column(db.DateTime, default=datetime.utcnow)
    decided_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    decided_at = db.Column(db.DateTime, nullable=True)
    decision_notes = db.Column(db.Text, nullable=True)

    patient = db.relationship("Patient", back_populates="allocation_requests")
    resource = db.relationship("Resource", back_populates="allocation_requests")
    requester = db.relationship("User", foreign_keys=[requested_by])
    decider = db.relationship("User", foreign_keys=[decided_by])

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "resource_id": self.resource_id,
            "requested_by": self.requested_by,
            "quantity": self.quantity,
            "status": self.status,
            "justification": self.justification,
            "requested_at": self.requested_at.isoformat() if self.requested_at else None,
            "decided_by": self.decided_by,
            "decided_at": self.decided_at.isoformat() if self.decided_at else None,
            "decision_notes": self.decision_notes,
        }