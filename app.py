from flask import Flask, render_template, request, jsonify, send_file
import sqlite3
import threading
import time
import os
from datetime import datetime, timedelta
import pandas as pd

app = Flask(__name__)

# Simple database setup
def init_db():
    conn = sqlite3.connect('patients.db')
    c = conn.cursor()
    
    # Create patients table
    c.execute('''
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        dob TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        doctor TEXT,
        location TEXT,
        patient_type TEXT,
        insurance_carrier TEXT,
        member_id TEXT,
        group_number TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create appointments table
    c.execute('''
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        doctor TEXT,
        location TEXT,
        appointment_date TEXT,
        appointment_time TEXT,
        duration INTEGER,
        status TEXT DEFAULT 'scheduled',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Simple find patient function
def find_patient(name, dob):
    conn = sqlite3.connect('patients.db')
    c = conn.cursor()
    
    c.execute("SELECT * FROM patients WHERE name = ? AND dob = ?", (name, dob))
    patient = c.fetchone()
    
    conn.close()
    
    if patient:
        columns = ['id', 'name', 'dob', 'email', 'phone', 'doctor', 'location', 
                  'patient_type', 'insurance_carrier', 'member_id', 'group_number', 'created_at']
        return dict(zip(columns, patient))
    return None

# Simple create patient function
def create_patient(data):
    conn = sqlite3.connect('patients.db')
    c = conn.cursor()
    
    c.execute('''
    INSERT INTO patients (name, dob, email, phone, doctor, location, patient_type, insurance_carrier, member_id, group_number)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['name'], data['dob'], data.get('email'), data.get('phone'),
        data.get('doctor'), data.get('location'), data.get('patient_type', 'new'),
        data.get('insurance_carrier'), data.get('member_id'), data.get('group_number')
    ))
    
    patient_id = c.lastrowid
    conn.commit()
    conn.close()
    
    return patient_id

# Simple create appointment function
def create_appointment(patient_id, doctor, location, appointment_date, appointment_time, duration):
    conn = sqlite3.connect('patients.db')
    c = conn.cursor()
    
    c.execute('''
    INSERT INTO appointments (patient_id, doctor, location, appointment_date, appointment_time, duration)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (patient_id, doctor, location, appointment_date, appointment_time, duration))
    
    appointment_id = c.lastrowid
    conn.commit()
    conn.close()
    
    return appointment_id

# Simulated email service
def send_email(to_email, subject, body, attachment_path=None):
    print(f"SIMULATED EMAIL to {to_email}: {subject} - {body}")

# Simulated SMS service
def send_sms(phone_number, message):
    print(f"SIMULATED SMS to {phone_number}: {message}")

# Simulated calendar integration
def generate_availability(doctor=None, location=None, date=None):
    # Generate sample availability
    availability = {}
    start_date = datetime.now().date()
    
    for i in range(7):
        current_date = start_date + timedelta(days=i)
        date_str = current_date.strftime('%Y-%m-%d')
        availability[date_str] = {}
        
        for doc in ['Dr. Smith', 'Dr. Johnson', 'Dr. Williams']:
            for loc in ['Main Clinic', 'Downtown Clinic', 'North Clinic']:
                if (not doctor or doc == doctor) and (not location or loc == location):
                    # Generate time slots
                    slots = []
                    start_time = datetime.strptime('09:00', '%H:%M')
                    
                    for j in range(8):  # 4 hours of appointments
                        slot_time = (start_time + timedelta(minutes=30*j)).strftime('%H:%M')
                        slots.append(slot_time)
                    
                    availability[date_str][f"{doc} - {loc}"] = slots
    
    return availability

def book_slot(doctor, location, date, time, duration):
    print(f"SIMULATED BOOKING: {doctor} at {location} on {date} at {time} for {duration}min")
    return True

# API Routes
@app.route('/api/start_conversation', methods=['POST'])
def api_start_conversation():
    data = request.json
    name = data.get('name')
    dob = data.get('dob')
    
    if not name or not dob:
        return jsonify({'error': 'Name and date of birth are required'}), 400
    
    # Check if patient exists
    patient = find_patient(name, dob)
    
    if patient:
        return jsonify({
            'message': f"Welcome back, {name}! I see you're a returning patient.",
            'patient': patient,
            'is_new': False
        })
    else:
        return jsonify({
            'message': f"Nice to meet you, {name}! I see you're a new patient. Let's get some information to schedule your appointment.",
            'is_new': True
        })

@app.route('/api/select_doctor', methods=['POST'])
def api_select_doctor():
    data = request.json
    doctor = data.get('doctor')
    location = data.get('location')
    
    if not doctor or not location:
        return jsonify({'error': 'Doctor and location are required'}), 400
    
    # Generate availability
    availability = generate_availability(doctor, location)
    
    return jsonify({
        'message': f"Great! You've selected {doctor} at {location}. Here are the available dates:",
        'availability': availability
    })

@app.route('/api/complete_booking', methods=['POST'])
def api_complete_booking():
    data = request.json
    
    # Check if patient exists or create new
    patient = find_patient(data['name'], data['dob'])
    
    if patient:
        patient_id = patient['id']
        patient_type = patient['patient_type']
    else:
        # Create new patient
        patient_id = create_patient(data)
        patient_type = 'new'
    
    # Determine appointment duration
    duration = 60 if patient_type == 'new' else 30
    
    # Create appointment
    doctor, location = data['doctor_location'].split(' - ')
    appointment_id = create_appointment(
        patient_id, doctor, location, 
        data['appointment_date'], data['appointment_time'], duration
    )
    
    # Book the slot in the calendar
    book_slot(doctor, location, data['appointment_date'], data['appointment_time'], duration)
    
    # Send confirmation email
    subject = "Appointment Confirmation"
    body = f"Hello {data['name']},\n\nYour appointment has been confirmed with {doctor} at {location} on {data['appointment_date']} at {data['appointment_time']}.\n\nDuration: {duration} minutes\n\nPlease arrive 15 minutes early."
    send_email(data.get('email'), subject, body)
    
    # Send intake forms if new patient
    if patient_type == 'new':
        forms_subject = "Patient Intake Forms"
        forms_body = f"Hello {data['name']},\n\nPlease find attached the intake forms for your upcoming appointment. Please complete these forms before your appointment.\n\nThank you."
        send_email(data.get('email'), forms_subject, forms_body)
    
    return jsonify({
        'message': f"Appointment confirmed! Your appointment with {doctor} is scheduled for {data['appointment_date']} at {data['appointment_time']}. A confirmation has been sent to your email.",
        'appointment_id': appointment_id
    })

@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    """Get list of available doctors"""
    return jsonify(['Dr. Smith', 'Dr. Johnson', 'Dr. Williams'])

@app.route('/api/locations', methods=['GET'])
def get_locations():
    """Get list of available locations"""
    return jsonify(['Main Clinic', 'Downtown Clinic', 'North Clinic'])

# Main routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin_dashboard():
    # Simple admin view
    conn = sqlite3.connect('patients.db')
    
    # Get appointments
    appointments_df = pd.read_sql_query('''
        SELECT a.*, p.name as patient_name, p.email, p.phone 
        FROM appointments a 
        LEFT JOIN patients p ON a.patient_id = p.id 
        ORDER BY a.appointment_date, a.appointment_time
    ''', conn)
    
    # Get patients
    patients_df = pd.read_sql_query('SELECT * FROM patients ORDER BY created_at DESC', conn)
    
    conn.close()
    
    return render_template('admin.html', 
                         appointments=appointments_df.to_dict('records'),
                         patients=patients_df.to_dict('records'))

@app.route('/admin/export')
def admin_export():
    # Export data to Excel
    conn = sqlite3.connect('patients.db')
    
    # Get appointments with patient details
    appointments_df = pd.read_sql_query('''
        SELECT a.*, p.name as patient_name, p.email, p.phone, p.insurance_carrier, p.member_id, p.group_number 
        FROM appointments a 
        LEFT JOIN patients p ON a.patient_id = p.id 
        ORDER BY a.appointment_date, a.appointment_time
    ''', conn)
    
    # Get patients
    patients_df = pd.read_sql_query('SELECT * FROM patients ORDER BY created_at DESC', conn)
    
    conn.close()
    
    # Create Excel file
    filename = f"appointments_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        appointments_df.to_excel(writer, sheet_name='Appointments', index=False)
        patients_df.to_excel(writer, sheet_name='Patients', index=False)
    
    return send_file(filename, as_attachment=True)

@app.route('/congratulations')
def congratulations():
    return render_template('congratulations.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)