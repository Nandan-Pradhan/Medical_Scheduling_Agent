import unittest
import os
import sys
from datetime import datetime

# Add the parent directory to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from models.patient import Patient
from utils.database import db

class PatientTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = app.test_client()
        
        with app.app_context():
            db.create_all()
    
    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_create_patient(self):
        with app.app_context():
            patient = Patient(
                name='Test Patient',
                dob='1990-01-01',
                email='test@example.com',
                phone='555-123-4567',
                doctor='Dr. Test',
                location='Test Clinic',
                patient_type='new',
                insurance_carrier='Test Insurance',
                member_id='TEST123',
                group_number='GRP456'
            )
            patient.save()
            
            # Verify patient was created
            found_patient = Patient.query.filter_by(name='Test Patient').first()
            self.assertIsNotNone(found_patient)
            self.assertEqual(found_patient.email, 'test@example.com')
            self.assertEqual(found_patient.patient_type, 'new')
    
    def test_find_patient(self):
        with app.app_context():
            # Create a test patient
            patient = Patient(
                name='John Doe',
                dob='1985-03-15',
                email='john@example.com'
            )
            patient.save()
            
            # Test finding the patient
            found_patient = Patient.query.filter_by(name='John Doe', dob='1985-03-15').first()
            self.assertIsNotNone(found_patient)
            self.assertEqual(found_patient.email, 'john@example.com')
    
    def test_patient_to_dict(self):
        with app.app_context():
            patient = Patient(
                name='Test Patient',
                dob='1990-01-01',
                email='test@example.com'
            )
            patient.save()
            
            patient_dict = patient.to_dict()
            self.assertEqual(patient_dict['name'], 'Test Patient')
            self.assertEqual(patient_dict['dob'], '1990-01-01')
            self.assertEqual(patient_dict['email'], 'test@example.com')
            self.assertIn('id', patient_dict)
            self.assertIn('created_at', patient_dict)

if __name__ == '__main__':
    unittest.main()