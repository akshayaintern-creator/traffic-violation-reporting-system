from datetime import datetime

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, SelectField, FloatField, TextAreaField, DateField, TimeField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, Optional, NumberRange


def _strip_value(value):
    return value.strip() if value else value

class LoginForm(FlaskForm):
    username = StringField('Username or Email', validators=[DataRequired(), Length(min=1, max=120)])
    password = PasswordField('Password', validators=[DataRequired()])
    role = SelectField('Role', choices=[
        ('any', '-- Auto-Detect Role --'),
        ('admin', 'Administrator'),
        ('officer', 'Traffic Officer'),
        ('owner', 'Vehicle Owner')
    ], validators=[Optional()], default='any')
    submit = SubmitField('Sign In')


class RegisterForm(FlaskForm):
    role = SelectField('Account Role', choices=[
        ('owner', 'Vehicle Owner'),
        ('officer', 'Traffic Officer'),
        ('admin', 'System Administrator')
    ], default='owner', validators=[DataRequired()])
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=60)])
    email = StringField('Email Address', validators=[DataRequired(), Email(), Length(max=120)])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    phone = StringField('Phone Number', validators=[Optional(), Length(max=20)])
    
    # Owner-specific fields
    license_number = StringField('Driver License Number', validators=[Optional(), Length(max=50)])
    address = StringField('Residential Address', validators=[Optional(), Length(max=200)])
    
    # Officer-specific fields
    badge_number = StringField('Badge Number', validators=[Optional(), Length(max=30)])
    station_unit = StringField('Station / Precinct Unit', validators=[Optional(), Length(max=100)])
    
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Register Account')


class OfficerForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=60)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    badge_number = StringField('Badge Number', validators=[DataRequired(), Length(min=2, max=30)])
    station_unit = StringField('Precinct / Station Unit', validators=[DataRequired(), Length(max=100)])
    phone = StringField('Phone Number', validators=[Optional(), Length(max=20)])
    password = PasswordField('Password', validators=[Optional(), Length(min=6)])
    submit = SubmitField('Save Traffic Officer')


class OwnerForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=60)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    license_number = StringField('Driver License Number', validators=[DataRequired(), Length(min=3, max=50)])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=5, max=20)])
    address = StringField('Residential Address', validators=[Optional(), Length(max=200)])
    password = PasswordField('Password', validators=[Optional(), Length(min=6)])
    submit = SubmitField('Save Vehicle Owner')


class VehicleForm(FlaskForm):
    registration_number = StringField('License Plate / Registration No.', validators=[DataRequired(), Length(min=2, max=30)])
    owner_id = SelectField('Vehicle Owner', coerce=int, validators=[DataRequired()])
    make = StringField('Make (e.g. Toyota, Ford)', validators=[DataRequired(), Length(max=50)])
    model = StringField('Model (e.g. Camry, Civic)', validators=[DataRequired(), Length(max=50)])
    color = StringField('Color', validators=[DataRequired(), Length(max=30)])
    year = IntegerField('Year', validators=[DataRequired(), NumberRange(min=1900, max=2030)])
    vehicle_type = SelectField('Vehicle Type', choices=[
        ('Car', 'Car / Sedan'),
        ('Motorcycle', 'Motorcycle / Scooter'),
        ('SUV', 'SUV / Crossover'),
        ('Truck', 'Truck / Commercial'),
        ('Van', 'Van / Minivan')
    ], validators=[DataRequired()])
    submit = SubmitField('Save Vehicle')


class OwnerVehicleForm(FlaskForm):
    registration_number = StringField(
        'Vehicle Registration Number',
        filters=[_strip_value],
        validators=[DataRequired(), Length(min=2, max=30)]
    )
    make = StringField('Vehicle Make', filters=[_strip_value], validators=[DataRequired(), Length(max=50)])
    model = StringField('Vehicle Model', filters=[_strip_value], validators=[DataRequired(), Length(max=50)])
    color = StringField('Vehicle Color', filters=[_strip_value], validators=[DataRequired(), Length(max=30)])
    year = IntegerField(
        'Manufacturing Year',
        validators=[DataRequired(), NumberRange(min=1886, max=datetime.now().year + 1)]
    )
    vehicle_type = SelectField('Vehicle Type', choices=[
        ('Car', 'Car / Sedan'),
        ('Motorcycle', 'Motorcycle / Scooter'),
        ('SUV', 'SUV / Crossover'),
        ('Truck', 'Truck / Commercial'),
        ('Van', 'Van / Minivan')
    ], validators=[DataRequired()])
    submit = SubmitField('Register Vehicle')


class CategoryForm(FlaskForm):
    code = StringField('Violation Code (e.g., SPD-01)', validators=[DataRequired(), Length(min=2, max=20)])
    name = StringField('Violation Category Name', validators=[DataRequired(), Length(min=2, max=100)])
    fine_amount = FloatField('Fine Amount ($)', validators=[DataRequired(), NumberRange(min=0)])
    description = TextAreaField('Description / Statutory Reference', validators=[Optional()])
    submit = SubmitField('Save Violation Category')


class ViolationReportForm(FlaskForm):
    registration_number = StringField('Vehicle Registration No.', validators=[DataRequired(), Length(min=2, max=30)])
    category_id = SelectField('Violation Category', coerce=int, validators=[DataRequired()])
    violation_date = StringField('Date of Violation (YYYY-MM-DD)', validators=[DataRequired()])
    violation_time = StringField('Time of Violation (HH:MM)', validators=[DataRequired()])
    location = StringField('Location / Street Address', validators=[DataRequired(), Length(min=3, max=200)])
    description = TextAreaField('Officer Remarks / Details', validators=[Optional()])
    evidence_image = FileField('Upload Evidence Photo', validators=[
        FileAllowed(['jpg', 'png', 'jpeg', 'webp', 'gif'], 'Images only!')
    ])
    submit = SubmitField('Submit Violation Report')
