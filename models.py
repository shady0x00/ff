from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='donor')  # 'donor' or 'admin'

    # Donor profile fields
    full_name = db.Column(db.String(120), default='')
    age = db.Column(db.Integer)
    blood_type = db.Column(db.String(5))  # A+, A-, B+, B-, AB+, AB-, O+, O-
    location = db.Column(db.String(200), default='')
    phone = db.Column(db.String(20), default='')
    is_available = db.Column(db.Boolean, default=True)
    profile_complete = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    donations = db.relationship('Donation', backref='donor', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'age': self.age,
            'blood_type': self.blood_type,
            'location': self.location,
            'phone': self.phone,
            'is_available': self.is_available,
            'role': self.role,
            'profile_complete': self.profile_complete,
            'created_at': self.created_at.strftime('%Y-%m-%d') if self.created_at else None
        }


class BloodRequest(db.Model):
    __tablename__ = 'blood_requests'

    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    patient_name = db.Column(db.String(120), nullable=False)
    blood_type = db.Column(db.String(5), nullable=False)
    units_needed = db.Column(db.Integer, default=1)
    hospital = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    urgency = db.Column(db.String(20), default='normal')  # 'low', 'normal', 'urgent', 'critical'
    contact_phone = db.Column(db.String(20), nullable=False)
    contact_email = db.Column(db.String(120))
    notes = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')  # 'active', 'fulfilled', 'cancelled'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    requester = db.relationship('User', backref='requests_made')

    def to_dict(self):
        return {
            'id': self.id,
            'requester_id': self.requester_id,
            'requester_name': self.requester.full_name or self.requester.username,
            'patient_name': self.patient_name,
            'blood_type': self.blood_type,
            'units_needed': self.units_needed,
            'hospital': self.hospital,
            'location': self.location,
            'urgency': self.urgency,
            'contact_phone': self.contact_phone,
            'contact_email': self.contact_email,
            'notes': self.notes,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None
        }


class Donation(db.Model):
    __tablename__ = 'donations'

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    request_id = db.Column(db.Integer, db.ForeignKey('blood_requests.id'), nullable=True)
    blood_type = db.Column(db.String(5), nullable=False)
    units = db.Column(db.Integer, default=1)
    hospital = db.Column(db.String(200))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)

    request = db.relationship('BloodRequest', backref='donations')

    def to_dict(self):
        return {
            'id': self.id,
            'donor_id': self.donor_id,
            'request_id': self.request_id,
            'blood_type': self.blood_type,
            'units': self.units,
            'hospital': self.hospital,
            'date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'notes': self.notes
        }
