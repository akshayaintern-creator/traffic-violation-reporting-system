from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='owner') # 'admin', 'officer', 'owner'
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    officer_profile = db.relationship('TrafficOfficer', backref='user', uselist=False, cascade="all, delete-orphan")
    owner_profile = db.relationship('VehicleOwner', backref='user', uselist=False, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == 'admin'

    def is_officer(self):
        return self.role == 'officer'

    def is_owner(self):
        return self.role == 'owner'

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class TrafficOfficer(db.Model):
    __tablename__ = 'traffic_officers'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True)
    badge_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    station_unit = db.Column(db.String(100), nullable=False, default='Central Precinct')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    reports = db.relationship('ViolationReport', backref='officer', lazy='dynamic')

    def __repr__(self):
        return f'<TrafficOfficer Badge:{self.badge_number}>'


class VehicleOwner(db.Model):
    __tablename__ = 'vehicle_owners'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True)
    license_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    address = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    vehicles = db.relationship('Vehicle', backref='owner', lazy='dynamic', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<VehicleOwner {self.license_number}>'


class Vehicle(db.Model):
    __tablename__ = 'vehicles'

    id = db.Column(db.Integer, primary_key=True)
    registration_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('vehicle_owners.id', ondelete='CASCADE'), nullable=False)
    make = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    color = db.Column(db.String(30), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    vehicle_type = db.Column(db.String(30), nullable=False, default='Car') # Car, Motorcycle, Truck, SUV
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    violations = db.relationship('ViolationReport', backref='vehicle', lazy='dynamic', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Vehicle {self.registration_number}>'


class ViolationCategory(db.Model):
    __tablename__ = 'violation_categories'

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    fine_amount = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    violations = db.relationship('ViolationReport', backref='category', lazy='dynamic')

    def __repr__(self):
        return f'<ViolationCategory {self.code} - ${self.fine_amount}>'


class ViolationReport(db.Model):
    __tablename__ = 'violation_reports'

    id = db.Column(db.Integer, primary_key=True)
    report_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False)
    officer_id = db.Column(db.Integer, db.ForeignKey('traffic_officers.id', ondelete='SET NULL'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('violation_categories.id', ondelete='RESTRICT'), nullable=False)
    
    violation_date = db.Column(db.String(20), nullable=False) # YYYY-MM-DD
    violation_time = db.Column(db.String(20), nullable=False) # HH:MM
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    fine_amount = db.Column(db.Float, nullable=False)
    evidence_image = db.Column(db.String(255), nullable=True) # filename stored in uploads folder
    status = db.Column(db.String(20), nullable=False, default='Pending') # 'Pending', 'Paid', 'Disputed', 'Resolved'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<ViolationReport {self.report_number}>'
