from datetime import date, time

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database import crud, models

router = APIRouter(prefix="/database", tags=["Database"])


# Request Schemas

class DepartmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class DoctorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    specialization: str = Field(min_length=2, max_length=100)
    department_id: int


class ScheduleCreate(BaseModel):
    doctor_id: int
    day: str
    start_time: time
    end_time: time


class AppointmentCreate(BaseModel):
    patient_name: str = Field(min_length=2, max_length=100)
    patient_phone: str = Field(min_length=10, max_length=15)
    doctor_id: int
    appointment_date: date
    appointment_time: time


# Department Routes

@router.get("/departments")
def list_departments(db: Session = Depends(get_db)):
    return crud.get_departments(db)


@router.post("/departments")
def add_department(
    request: DepartmentCreate,
    db: Session = Depends(get_db)
):
    return crud.create_department(db, request.name)


# Doctor Routes

@router.get("/doctors")
def list_doctors(db: Session = Depends(get_db)):
    return crud.get_doctors(db)


@router.post("/doctors")
def add_doctor(
    request: DoctorCreate,
    db: Session = Depends(get_db)
):
    department = next(
        (item for item in crud.get_departments(db)
         if item.id == request.department_id),
        None
    )

    if not department:
        raise HTTPException(404, "Department not found")

    return crud.create_doctor(
        db,
        request.name,
        request.specialization,
        request.department_id
    )


# Schedule Routes

@router.post("/schedules")
def add_schedule(
    request: ScheduleCreate,
    db: Session = Depends(get_db)
):
    doctor = crud.get_doctor(db, request.doctor_id)

    if not doctor:
        raise HTTPException(404, "Doctor not found")

    if request.start_time >= request.end_time:
        raise HTTPException(400, "Invalid schedule time")

    valid_days = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    if request.day not in valid_days:
        raise HTTPException(400, "Invalid day")

    return crud.create_schedule(
        db,
        request.doctor_id,
        request.day,
        request.start_time,
        request.end_time
    )


# Appointment Routes

@router.get("/appointments")
def list_appointments(db: Session = Depends(get_db)):
    return crud.get_appointments(db)


@router.get("/appointments/{appointment_id}")
def get_appointment_details(
    appointment_id: int,
    db: Session = Depends(get_db)
):
    appointment = crud.get_appointment(db, appointment_id)

    if not appointment:
        raise HTTPException(404, "Appointment not found")

    return appointment


@router.post("/appointments")
def book_appointment(
    request: AppointmentCreate,
    db: Session = Depends(get_db)
):
    doctor = crud.get_doctor(db, request.doctor_id)

    if not doctor or not doctor.is_available:
        raise HTTPException(404, "Doctor unavailable")

    if request.appointment_date < date.today():
        raise HTTPException(400, "Appointment date cannot be in the past")

    day = request.appointment_date.strftime("%A")

    schedules = crud.get_doctor_schedules(db, request.doctor_id)

    valid_slot = any(
        schedule.day == day
        and schedule.start_time <= request.appointment_time
        and request.appointment_time < schedule.end_time
        for schedule in schedules
    )

    if not valid_slot:
        raise HTTPException(
            400,
            "Doctor is not available at the requested time"
        )

    existing = crud.get_appointment_for_slot(
        db,
        request.doctor_id,
        request.appointment_date,
        request.appointment_time
    )

    if existing:
        raise HTTPException(409, "This appointment slot is already booked")

    try:
        appointment = crud.create_appointment(
            db,
            request.patient_name,
            request.patient_phone,
            request.doctor_id,
            request.appointment_date,
            request.appointment_time
        )
    except Exception:
        db.rollback()
        raise HTTPException(500, "Appointment booking failed")

    return {
        "message": "Appointment booked successfully",
        "appointment": appointment
    }


@router.delete("/appointments/{appointment_id}")
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db)
):
    appointment = crud.get_appointment(db, appointment_id)

    if not appointment:
        raise HTTPException(404, "Appointment not found")

    if appointment.status == "cancelled":
        raise HTTPException(400, "Appointment already cancelled")

    appointment.status = "cancelled"
    db.commit()
    db.refresh(appointment)

    return {
        "message": "Appointment cancelled successfully",
        "appointment_id": appointment.id,
        "status": appointment.status
    }