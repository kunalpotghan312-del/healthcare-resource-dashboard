from app.extensions import db


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    location = db.Column(db.String(120), nullable=True)

    users = db.relationship("User", back_populates="department")
    resources = db.relationship("Resource", back_populates="department")
    patients = db.relationship("Patient", back_populates="department")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "location": self.location}