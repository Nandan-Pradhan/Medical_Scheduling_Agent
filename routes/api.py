from flask import Blueprint, request, jsonify
from utils.database import find_patient, create_patient, create_appointment
from utils.calendar_integration import generate_availability, book_slot, get_available_doctors, get_available_locations
from utils.email_service import send_email
from models.appointment import Appointment
from models.patient import Patient
from routes.auth import login_required
import pandas as pd
from datetime import datetime

api_bp = Blueprint('api', __name__)

def parse_input_date(date_str):
    """Parse date from various formats to YYYY-MM-DD"""
    if not date_str:
        return None
    
    # Try different date formats
    for fmt in ('%Y-%m-%d', '%d-%m-%Y', '%m-%d-%Y', '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d'):
        try:
            date_obj = datetime.strptime(date_str, fmt)
            return date_obj.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    return None

@app.route('/api/start_conversation', methods=['POST'])
def api_start_conversation():
    data = request.json
    name = data.get('name')
    dob = data.get('dob')
    
    print(f"Received name: {name}, dob: {dob}")  # Debug logging
    
    if not name or not dob:
        return jsonify({'error': 'Name and date of birth are required'}), 400
    
    # Check if patient exists
    patient = find_patient(name, dob)
    
    if patient:
        return jsonify({
            'message': f"Welcome back, {name}! I see you're a returning patient.",
            'patient': patient.to_dict(),
            'is_new': False
        })
    else:
        return jsonify({
            'message': f"Nice to meet you, {name}! I see you're a new patient. Let's get some information to schedule your appointment.",
            'is_new': True
        })

@api_bp.route('/api/complete_booking', methods=['POST'])
def complete_booking():
    data = request.json
    
    # Parse dates
    dob = parse_input_date(data.get('dob'))
    appointment_date = parse_input_date(data.get('appointment_date'))
    
    if not dob or not appointment_date:
        return jsonify({'error': 'Invalid date format. Please use DD-MM-YYYY or YYYY-MM-DD format.'}), 400
    
    # Update data with parsed dates
    data['dob'] = dob
    data['appointment_date'] = appointment_date
    
    # Check if patient exists or create new
    patient = find_patient(data['name'], data['dob'])
    
    if patient:
        patient_id = patient.id
        patient_type = patient.patient_type
    else:
        # Create new patient
        patient_id = create_patient(data)
        patient_type = data['patient_type']
    
    # Determine appointment duration
    duration = 60 if patient_type == 'new' else 30
    
    # Create appointment
    doctor = data['doctor']
    location = data['location']
    appointment_id = create_appointment(
        patient_id, doctor, location, 
        data['appointment_date'], data['appointment_time'], duration
    )
    
    # Book the slot in the calendar
    success = book_slot(doctor, location, data['appointment_date'], data['appointment_time'], duration)
    
    if not success:
        return jsonify({'error': 'Failed to book the appointment slot. It may no longer be available.'}), 400
    
    # Get patient info for confirmation
    patient = find_patient(data['name'], data['dob'])
    
    # Send confirmation email
    subject = "Appointment Confirmation"
    body = f"Hello {data['name']},\n\nYour appointment has been confirmed with {doctor} at {location} on {data['appointment_date']} at {data['appointment_time']}.\n\nDuration: {duration} minutes\n\nPlease arrive 15 minutes early."
    send_email(data['email'], subject, body)
    
    # Send intake forms if new patient
    if patient_type == 'new':
        forms_subject = "Patient Intake Forms"
        forms_body = f"Hello {data['name']},\n\nPlease find attached the intake forms for your upcoming appointment. Please complete these forms before your appointment.\n\nThank you."
        forms_path = "static/forms/intake-form.pdf"
        send_email(data['email'], forms_subject, forms_body, forms_path)
    
    return jsonify({
        'message': f"Appointment confirmed! Your appointment with {doctor} is scheduled for {data['appointment_date']} at {data['appointment_time']}. A confirmation has been sent to your email.",
        'appointment_id': appointment_id
    })

# Keep the other routes as they were
@api_bp.route('/api/doctors', methods=['GET'])
def get_doctors():
    doctors = get_available_doctors()
    return jsonify(doctors)

@api_bp.route('/api/locations', methods=['GET'])
def get_locations():
    doctor = request.args.get('doctor')
    locations = get_available_locations(doctor)
    return jsonify(locations)

@api_bp.route('/api/select_doctor', methods=['POST'])
def select_doctor():
    data = request.json
    doctor = data.get('doctor')
    location = data.get('location')
    
    if not doctor or not location:
        return jsonify({'error': 'Doctor and location are required'}), 400
    
    availability = generate_availability(doctor, location)
    return jsonify({
        'message': f"Great! You've selected {doctor} at {location}. Here are the available dates:",
        'availability': availability
    })

@api_bp.route('/api/select_date', methods=['POST'])
def select_date():
    data = request.json
    date_str = data.get('date')
    doctor = data.get('doctor')
    location = data.get('location')
    
    if not date_str or not doctor or not location:
        return jsonify({'error': 'Date, doctor, and location are required'}), 400
    
    # Parse the date
    date = parse_input_date(date_str)
    if not date:
        return jsonify({'error': 'Invalid date format. Please use DD-MM-YYYY or YYYY-MM-DD format.'}), 400
    
    availability = generate_availability(doctor, location, date)
    
    if date in availability:
        times = list(availability[date].values())[0]
        return jsonify({
            'message': f"Available times on {date}:",
            'times': times
        })
    else:
        return jsonify({'error': 'No availability found for the selected date'}), 400

@app.route('/api/check_date_availability', methods=['POST'])
def api_check_date_availability():
    data = request.json
    doctor = data.get('doctor')
    location = data.get('location')
    date = data.get('date')
    
    if not doctor or not location or not date:
        return jsonify({'error': 'Doctor, location, and date are required'}), 400
    
    # Generate availability for this specific date, doctor, and location
    availability = generate_availability(doctor, location, date)
    
    if date in availability:
        times = list(availability[date].values())[0]  # Get times for this doctor-location
        return jsonify({
            'message': f"Available times on {date}:",
            'times': times
        })
    else:
        return jsonify({'error': 'No availability found for the selected date'}), 400

