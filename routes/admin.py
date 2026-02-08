from flask import Blueprint, render_template, send_file
from models.appointment import Appointment
from models.patient import Patient
from routes.auth import login_required, admin_required
import pandas as pd
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin')
@login_required
def admin_dashboard():
    appointments = Appointment.query.join(Patient).all()
    return render_template('admin.html', appointments=appointments)

@admin_bp.route('/admin/export')
@admin_required
def export_data():
    # Get all appointments with patient details
    appointments = Appointment.query.join(Patient).all()
    
    # Create DataFrame
    data = []
    for appt in appointments:
        patient = Patient.query.get(appt.patient_id)
        data.append({
            'Appointment ID': appt.id,
            'Patient Name': patient.name,
            'Patient Email': patient.email,
            'Patient Phone': patient.phone,
            'Doctor': appt.doctor,
            'Location': appt.location,
            'Date': appt.appointment_date,
            'Time': appt.appointment_time,
            'Duration': appt.duration,
            'Status': appt.status,
            'Insurance Carrier': patient.insurance_carrier,
            'Member ID': patient.member_id,
            'Group Number': patient.group_number,
            'Created At': appt.created_at
        })
    
    df = pd.DataFrame(data)
    
    # Create Excel file
    filename = f"appointments_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df.to_excel(filename, index=False)
    
    return send_file(filename, as_attachment=True)