# models/patient.py
from extensions_db import db

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.String(10), nullable=False)  # YYYY-MM-DD
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    doctor = db.Column(db.String(100))
    location = db.Column(db.String(100))
    patient_type = db.Column(db.String(20), default='new')  # 'new' or 'returning'
    insurance_carrier = db.Column(db.String(100))
    member_id = db.Column(db.String(50))
    group_number = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'dob': self.dob,
            'email': self.email,
            'phone': self.phone,
            'doctor': self.doctor,
            'location': self.location,
            'patient_type': self.patient_type,
            'insurance_carrier': self.insurance_carrier,
            'member_id': self.member_id,
            'group_number': self.group_number,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def save(self):
        db.session.add(self)
        db.session.commit()