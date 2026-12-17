from sqlalchemy.orm import Session
from backend.database import models


# Department operations

def create_department(db: Session, name: str):
    department = models.Department(name=name)
    db.add(department)
    db.commit()
    db.refresh(department)
    return department


def get_departments(db: Session):
    return db.query(models.Department).all()


# Doctor operations

def create_doctor(db: Session, name: str, specialization: str, department_id: int):
    doctor = models.Doctor(
        name=name,
        specialization=specialization,
        department_id=department_id
    )
    db.add(doctor)
    db.commit()
    db.refresh(doctor)
    return doctor


def get_doctors(db: Session):
    return db.query(models.Doctor).all()


def get_doctor(db: Session, doctor_id: int):
    return db.query(models.Doctor).filter(
        models.Doctor.id == doctor_id
    ).first()


# Schedule operations

def create_schedule(db: Session, doctor_id: int, day: str, start_time, end_time):
    schedule = models.DoctorSchedule(
        doctor_id=doctor_id,
        day=day,
        start_time=start_time,
        end_time=end_time
    )
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


def get_doctor_schedules(db: Session, doctor_id: int):
    return db.query(models.DoctorSchedule).filter(
        models.DoctorSchedule.doctor_id == doctor_id
    ).all()


# Appointment operations

def create_appointment(
    db: Session,
    patient_name: str,
    patient_phone: str,
    doctor_id: int,
    appointment_date,
    appointment_time
):
    appointment = models.Appointment(
        patient_name=patient_name,
        patient_phone=patient_phone,
        doctor_id=doctor_id,
        appointment_date=appointment_date,
        appointment_time=appointment_time
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


def get_appointments(db: Session):
    return db.query(models.Appointment).all()


def get_appointment(db: Session, appointment_id: int):
    return db.query(models.Appointment).filter(
        models.Appointment.id == appointment_id
    ).first()


def get_appointment_for_slot(db: Session, doctor_id: int, appointment_date, appointment_time):
    return db.query(models.Appointment).filter(
        models.Appointment.doctor_id == doctor_id,
        models.Appointment.appointment_date == appointment_date,
        models.Appointment.appointment_time == appointment_time,
        models.Appointment.status == "booked"
    ).first()