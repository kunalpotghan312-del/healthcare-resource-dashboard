from datetime import datetime
from app.extensions import db
from app.models import AllocationRequest, Resource, Patient, UtilizationLog, Alert
from app.utils.exceptions import BusinessValidationError


def create_allocation_request(patient_id, resource_id, requested_by, quantity, justification):
    patient = Patient.query.get(patient_id)
    if not patient:
        raise BusinessValidationError("Patient not found", 404)
    if patient.status != "admitted":
        raise BusinessValidationError("Cannot allocate resources to a discharged patient")

    resource = Resource.query.get(resource_id)
    if not resource:
        raise BusinessValidationError("Resource not found", 404)

    if quantity <= 0:
        raise BusinessValidationError("Quantity must be greater than zero")

    request_obj = AllocationRequest(
        patient_id=patient_id,
        resource_id=resource_id,
        requested_by=requested_by,
        quantity=quantity,
        justification=justification,
        status="pending",
    )
    db.session.add(request_obj)
    db.session.commit()
    return request_obj


def approve_allocation(request_id, decided_by, decision_notes=None):
    req = AllocationRequest.query.get(request_id)
    if not req:
        raise BusinessValidationError("Allocation request not found", 404)
    if req.status != "pending":
        raise BusinessValidationError(f"Request already {req.status}, cannot approve again")

    resource = req.resource
    if resource.available_capacity < req.quantity:
        raise BusinessValidationError(
            f"Insufficient capacity: requested {req.quantity}, "
            f"only {resource.available_capacity} available"
        )

    # Deduct capacity
    resource.available_capacity -= req.quantity
    req.status = "approved"
    req.decided_by = decided_by
    req.decided_at = datetime.utcnow()
    req.decision_notes = decision_notes

    db.session.add(resource)
    db.session.add(req)
    db.session.commit()

    _log_utilization(resource)
    _check_alert_threshold(resource)

    return req


def reject_allocation(request_id, decided_by, decision_notes=None):
    req = AllocationRequest.query.get(request_id)
    if not req:
        raise BusinessValidationError("Allocation request not found", 404)
    if req.status != "pending":
        raise BusinessValidationError(f"Request already {req.status}, cannot reject")

    req.status = "rejected"
    req.decided_by = decided_by
    req.decided_at = datetime.utcnow()
    req.decision_notes = decision_notes
    db.session.commit()
    return req


def release_allocation(request_id):
    """Called when a resource is returned/no longer needed — restores capacity."""
    req = AllocationRequest.query.get(request_id)
    if not req:
        raise BusinessValidationError("Allocation request not found", 404)
    if req.status != "approved":
        raise BusinessValidationError("Only approved requests can be released")

    resource = req.resource
    resource.available_capacity = min(
        resource.total_capacity, resource.available_capacity + req.quantity
    )
    req.status = "fulfilled"

    db.session.add(resource)
    db.session.add(req)
    db.session.commit()

    _log_utilization(resource)
    return req


def _log_utilization(resource):
    log = UtilizationLog(
        resource_id=resource.id,
        used_capacity=resource.used_capacity,
        total_capacity=resource.total_capacity,
        utilization_pct=resource.utilization_pct,
    )
    db.session.add(log)
    db.session.commit()


def _check_alert_threshold(resource):
    if resource.available_capacity < resource.threshold_min:
        existing = Alert.query.filter_by(resource_id=resource.id, resolved=False).first()
        if not existing:
            severity = "critical" if resource.available_capacity == 0 else "warning"
            alert = Alert(
                resource_id=resource.id,
                message=(
                    f"{resource.name} availability ({resource.available_capacity}) "
                    f"is below threshold ({resource.threshold_min})"
                ),
                severity=severity,
            )
            db.session.add(alert)
            db.session.commit()