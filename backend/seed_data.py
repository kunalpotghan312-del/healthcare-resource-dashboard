"""
Populates the database with realistic synthetic hospital data.
Run with: python seed_data.py
"""
import random
from faker import Faker
from app import create_app
from app.extensions import db
from app.models import User, Department, Resource, Patient, AllocationRequest

fake = Faker()
app = create_app()

DEPARTMENTS = ["Emergency", "ICU", "General Ward", "Pediatrics", "Cardiology", "Surgery"]
RESOURCE_BLUEPRINT = [
    # (type, name, total_capacity, threshold_min, unit)
    ("bed", "General Beds", 40, 8, "beds"),
    ("bed", "ICU Beds", 12, 3, "beds"),
    ("staff", "Nurses on Duty", 25, 6, "staff"),
    ("staff", "Doctors on Duty", 10, 2, "staff"),
    ("equipment", "Ventilators", 8, 2, "units"),
    ("equipment", "Infusion Pumps", 20, 5, "units"),
    ("ambulance", "Ambulances", 5, 1, "vehicles"),
]


def run():
    with app.app_context():
        print("Dropping and recreating tables...")
        db.drop_all()
        db.create_all()

        # Departments
        departments = []
        for name in DEPARTMENTS:
            dept = Department(name=name, location=f"{fake.city()} Wing")
            db.session.add(dept)
            departments.append(dept)
        db.session.commit()

        # Users: 1 admin, 1 manager per department, 2 staff per department
        admin = User(name="System Admin", email="admin@hospital.com", role="admin")
        admin.set_password("Admin123!")
        db.session.add(admin)

        users = []
        for dept in departments:
            manager = User(
                name=fake.name(), email=f"manager.{dept.name.lower().replace(' ', '')}@hospital.com",
                role="manager", department_id=dept.id
            )
            manager.set_password("Manager123!")
            db.session.add(manager)
            users.append(manager)

            for _ in range(2):
                staff = User(
                    name=fake.name(),
                    email=fake.unique.email(),
                    role="staff", department_id=dept.id
                )
                staff.set_password("Staff123!")
                db.session.add(staff)
                users.append(staff)
        db.session.commit()

        # Resources per department
        resources = []
        for dept in departments:
            for r_type, name, total, threshold, unit in RESOURCE_BLUEPRINT:
                used = random.randint(0, int(total * 0.7))
                resource = Resource(
                    department_id=dept.id,
                    type=r_type,
                    name=name,
                    total_capacity=total,
                    available_capacity=total - used,
                    unit=unit,
                    threshold_min=threshold,
                )
                db.session.add(resource)
                resources.append(resource)
        db.session.commit()

        # Patients: ~15 per department, mix of admitted/discharged
        patients = []
        for dept in departments:
            for _ in range(15):
                admitted = random.random() > 0.25
                patient = Patient(
                    name=fake.name(),
                    age=random.randint(1, 95),
                    gender=random.choice(["male", "female", "other"]),
                    department_id=dept.id,
                    status="admitted" if admitted else "discharged",
                    condition_severity=random.choices(
                        ["low", "moderate", "critical"], weights=[0.5, 0.35, 0.15]
                    )[0],
                )
                if not admitted:
                    patient.discharge_date = fake.date_time_this_month()
                db.session.add(patient)
                patients.append(patient)
        db.session.commit()

        # Allocation requests: mix of pending/approved/rejected
        dept_resources = {}
        dept_patients = {}
        for r in resources:
            dept_resources.setdefault(r.department_id, []).append(r)
        for p in patients:
            dept_patients.setdefault(p.department_id, []).append(p)
        dept_staff = {}
        for u in users:
            if u.department_id:
                dept_staff.setdefault(u.department_id, []).append(u)

        for dept in departments:
            admitted_patients = [p for p in dept_patients.get(dept.id, []) if p.status == "admitted"]
            for patient in admitted_patients[:8]:
                resource = random.choice(dept_resources[dept.id])
                requester = random.choice(dept_staff[dept.id])
                status = random.choices(
                    ["pending", "approved", "rejected"], weights=[0.3, 0.55, 0.15]
                )[0]
                req = AllocationRequest(
                    patient_id=patient.id,
                    resource_id=resource.id,
                    requested_by=requester.id,
                    quantity=random.randint(1, 2),
                    justification=f"{patient.condition_severity.title()} condition requires {resource.name.lower()}",
                    status=status,
                )
                if status in ("approved", "rejected"):
                    manager = next(u for u in dept_staff[dept.id] if u.role == "manager")
                    req.decided_by = manager.id
                db.session.add(req)
        db.session.commit()

        print(f"Seeded: {len(departments)} departments, {len(users)+1} users, "
              f"{len(resources)} resources, {len(patients)} patients.")
        print("Login as admin: admin@hospital.com / Admin123!")


if __name__ == "__main__":
    run()