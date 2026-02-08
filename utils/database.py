# utils/database.py
from extensions_db import db

def init_db(app):
    db.init_app(app)
    with app.app_context():
        # Import models inside the function to avoid circular imports
        from models.patient import Patient
        from models.appointment import Appointment
        
        db.create_all()
        # Add sample data if needed
        if Patient.query.count() == 0:
            add_sample_data()

def add_sample_data():
    # Import models inside the function
    from models.patient import Patient
    from models.appointment import Appointment
    
    # Add sample patients
    sample_patients = [
        Patient(
            name='John Doe', 
            dob='1985-03-15', 
            email='john@example.com', 
            phone='555-1234', 
            doctor='Dr. Smith', 
            location='Main Clinic', 
            patient_type='returning', 
            insurance_carrier='Blue Cross', 
            member_id='M12345', 
            group_number='G67890'
        ),
        Patient(
            name='Jane Smith', 
            dob='1990-07-22', 
            email='jane@example.com', 
            phone='555-5678', 
            doctor='Dr. Johnson', 
            location='Downtown Clinic', 
            patient_type='new', 
            insurance_carrier='Aetna', 
            member_id='M54321', 
            group_number='G09876'
        )
    ]
    
    for patient in sample_patients:
        db.session.add(patient)
    
    db.session.commit()

def find_patient(name, dob):
    # For testing, always return None to simulate new patient
    print(f"Looking for patient: {name}, {dob}")
    return None

def create_patient(data):
    from models.patient import Patient
    patient = Patient(
        name=data['name'],
        dob=data['dob'],
        email=data.get('email'),
        phone=data.get('phone'),
        doctor=data.get('doctor'),
        location=data.get('location'),
        patient_type=data.get('patient_type', 'new'),
        insurance_carrier=data.get('insurance_carrier'),
        member_id=data.get('member_id'),
        group_number=data.get('group_number')
    )
    
    db.session.add(patient)
    db.session.commit()
    return patient.id

def create_appointment(patient_id, doctor, location, appointment_date, appointment_time, duration):
    from models.appointment import Appointment
    appointment = Appointment(
        patient_id=patient_id,
        doctor=doctor,
        location=location,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        duration=duration,
        status='scheduled'
    )
    
    db.session.add(appointment)
    db.session.commit()
    return appointment.id