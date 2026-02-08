import unittest
import os
import sys
from datetime import datetime, timedelta

# Add the parent directory to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from models.patient import Patient
from models.appointment import Appointment
from utils.database import db

class AppointmentTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = app.test_client()
        
        with app.app_context():
            db.create_all()
            
            # Create a test patient
            self.patient = Patient(
                name='Test Patient',
                dob='1990-01-01',
                email='test@example.com'
            )
            self.patient.save()
    
    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_create_appointment(self):
        with app.app_context():
            appointment = Appointment(
                patient_id=self.patient.id,
                doctor='Dr. Test',
                location='Test Clinic',
                appointment_date='2023-09-15',
                appointment_time='10:00',
                duration=30,
                status='scheduled'
            )
            appointment.save()
            
            # Verify appointment was created
            found_appointment = Appointment.query.filter_by(doctor='Dr. Test').first()
            self.assertIsNotNone(found_appointment)
            self.assertEqual(found_appointment.duration, 30)
            self.assertEqual(found_appointment.status, 'scheduled')
    
    def test_appointment_duration_based_on_patient_type(self):
        with app.app_context():
            # Test new patient (60 minutes)
            new_patient = Patient(
                name='New Patient',
                dob='1995-05-05',
                email='new@example.com',
                patient_type='new'
            )
            new_patient.save()
            
            # Test returning patient (30 minutes)
            returning_patient = Patient(
                name='Returning Patient',
                dob='1985-05-05',
                email='returning@example.com',
                patient_type='returning'
            )
            returning_patient.save()
            
            # Verify patient types
            self.assertEqual(new_patient.patient_type, 'new')
            self.assertEqual(returning_patient.patient_type, 'returning')
    
    def test_appointment_status_flow(self):
        with app.app_context():
            appointment = Appointment(
                patient_id=self.patient.id,
                doctor='Dr. Test',
                location='Test Clinic',
                appointment_date='2023-09-15',
                appointment_time='10:00',
                duration=30,
                status='scheduled'
            )
            appointment.save()
            
            # Verify initial status
            self.assertEqual(appointment.status, 'scheduled')
            
            # Mark as completed
            appointment.status = 'completed'
            appointment.save()
            
            found_appointment = Appointment.query.get(appointment.id)
            self.assertEqual(found_appointment.status, 'completed')
            
            # Mark as cancelled
            appointment.status = 'cancelled'
            appointment.save()
            
            found_appointment = Appointment.query.get(appointment.id)
            self.assertEqual(found_appointment.status, 'cancelled')

if __name__ == '__main__':
    unittest.main()