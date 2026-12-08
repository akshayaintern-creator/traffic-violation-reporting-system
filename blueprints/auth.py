from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, VehicleOwner, TrafficOfficer
from forms import LoginForm, RegisterForm

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login', next=request.url))
            if current_user.role not in roles:
                flash('Access denied: You do not have permission to view this resource.', 'danger')
                if current_user.is_admin():
                    return redirect(url_for('admin.dashboard'))
                elif current_user.is_officer():
                    return redirect(url_for('officer.dashboard'))
                else:
                    return redirect(url_for('owner.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        elif current_user.is_officer():
            return redirect(url_for('officer.dashboard'))
        else:
            return redirect(url_for('owner.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user_input = form.username.data.strip()
        user = User.query.filter(
            (db.func.lower(User.username) == user_input.lower()) |
            (db.func.lower(User.email) == user_input.lower())
        ).first()

        if user and user.check_password(form.password.data):
            login_user(user, remember=True)
            flash(f'Welcome back, {user.full_name}!', 'success')
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            
            if user.is_admin():
                return redirect(url_for('admin.dashboard'))
            elif user.is_officer():
                return redirect(url_for('officer.dashboard'))
            else:
                return redirect(url_for('owner.dashboard'))
        else:
            flash('Invalid username/email or password.', 'danger')
    elif request.method == 'POST':
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'Validation Error ({field}): {error}', 'danger')

    return render_template('auth/login.html', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        elif current_user.is_officer():
            return redirect(url_for('officer.dashboard'))
        else:
            return redirect(url_for('owner.dashboard'))

    form = RegisterForm()
    if form.validate_on_submit():
        selected_role = form.role.data.strip() if form.role.data else 'owner'

        existing_username = User.query.filter(db.func.lower(User.username) == form.username.data.strip().lower()).first()
        if existing_username:
            flash('Username is already registered. Please choose another username.', 'danger')
            return render_template('auth/register.html', form=form)

        existing_email = User.query.filter(db.func.lower(User.email) == form.email.data.strip().lower()).first()
        if existing_email:
            flash('Email address is already registered. Please sign in or use another email.', 'danger')
            return render_template('auth/register.html', form=form)

        if selected_role == 'owner':
            license_no = form.license_number.data.strip().upper() if form.license_number.data else ''
            if not license_no:
                flash('Driver license number is required for vehicle owners.', 'danger')
                return render_template('auth/register.html', form=form)

            existing_license = VehicleOwner.query.filter(db.func.lower(VehicleOwner.license_number) == license_no.lower()).first()
            if existing_license:
                flash('Driver license number is already registered in the system.', 'danger')
                return render_template('auth/register.html', form=form)

            new_user = User(
                username=form.username.data.strip(),
                email=form.email.data.strip(),
                role='owner',
                full_name=form.full_name.data.strip(),
                phone=form.phone.data.strip() if form.phone.data else None
            )
            new_user.set_password(form.password.data)
            db.session.add(new_user)
            db.session.flush()

            new_owner = VehicleOwner(
                user_id=new_user.id,
                license_number=license_no,
                address=form.address.data.strip() if form.address.data else None
            )
            db.session.add(new_owner)
            db.session.commit()

            login_user(new_user, remember=True)
            flash('Account registered successfully! Welcome to your Vehicle Owner Portal.', 'success')
            return redirect(url_for('owner.dashboard'))

        elif selected_role == 'officer':
            badge_no = form.badge_number.data.strip().upper() if form.badge_number.data else ''
            if not badge_no:
                flash('Badge number is required for traffic officers.', 'danger')
                return render_template('auth/register.html', form=form)

            existing_badge = TrafficOfficer.query.filter(db.func.lower(TrafficOfficer.badge_number) == badge_no.lower()).first()
            if existing_badge:
                flash('Badge number is already registered in the system.', 'danger')
                return render_template('auth/register.html', form=form)

            station = form.station_unit.data.strip() if form.station_unit.data else 'Central Precinct'

            new_user = User(
                username=form.username.data.strip(),
                email=form.email.data.strip(),
                role='officer',
                full_name=form.full_name.data.strip(),
                phone=form.phone.data.strip() if form.phone.data else None
            )
            new_user.set_password(form.password.data)
            db.session.add(new_user)
            db.session.flush()

            new_officer = TrafficOfficer(
                user_id=new_user.id,
                badge_number=badge_no,
                station_unit=station
            )
            db.session.add(new_officer)
            db.session.commit()

            login_user(new_user, remember=True)
            flash('Officer account registered successfully! Welcome to the Officer Portal.', 'success')
            return redirect(url_for('officer.dashboard'))

        elif selected_role == 'admin':
            new_user = User(
                username=form.username.data.strip(),
                email=form.email.data.strip(),
                role='admin',
                full_name=form.full_name.data.strip(),
                phone=form.phone.data.strip() if form.phone.data else None
            )
            new_user.set_password(form.password.data)
            db.session.add(new_user)
            db.session.commit()

            login_user(new_user, remember=True)
            flash('Administrator account registered successfully! Welcome to the Admin Portal.', 'success')
            return redirect(url_for('admin.dashboard'))

    elif request.method == 'POST':
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'Registration Error ({field}): {error}', 'danger')

    return render_template('auth/register.html', form=form)

@auth_bp.route('/logout')
def logout():
    logout_user()
    session.clear()
    flash('You have been logged out successfully.', 'info')
    response = redirect(url_for('auth.login'))
    response.delete_cookie('session', samesite='None', secure=True)
    response.delete_cookie('remember_token', samesite='None', secure=True)
    return response
