from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, User, TrafficOfficer, VehicleOwner, Vehicle, ViolationCategory, ViolationReport
from forms import OfficerForm, OwnerForm, VehicleForm, CategoryForm
from blueprints.auth import role_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@role_required('admin')
def dashboard():
    total_officers = TrafficOfficer.query.count()
    total_owners = VehicleOwner.query.count()
    total_vehicles = Vehicle.query.count()
    total_violations = ViolationReport.query.count()
    
    total_fine_res = db.session.query(func.sum(ViolationReport.fine_amount)).scalar()
    total_fine_amount = total_fine_res if total_fine_res else 0.0

    recent_violations = ViolationReport.query.order_by(ViolationReport.id.desc()).limit(7).all()

    # Category breakdown for Chart.js
    category_stats = db.session.query(
        ViolationCategory.name,
        func.count(ViolationReport.id)
    ).join(ViolationReport, ViolationCategory.id == ViolationReport.category_id, isouter=True)\
     .group_by(ViolationCategory.id)\
     .all()

    cat_labels = [c[0] for c in category_stats]
    cat_counts = [c[1] for c in category_stats]

    # Status breakdown
    status_stats = db.session.query(
        ViolationReport.status,
        func.count(ViolationReport.id)
    ).group_by(ViolationReport.status).all()

    status_dict = {s[0]: s[1] for s in status_stats}

    return render_template('admin/dashboard.html',
                           total_officers=total_officers,
                           total_owners=total_owners,
                           total_vehicles=total_vehicles,
                           total_violations=total_violations,
                           total_fine_amount=total_fine_amount,
                           recent_violations=recent_violations,
                           cat_labels=cat_labels,
                           cat_counts=cat_counts,
                           status_dict=status_dict)

# --- OFFICERS MANAGEMENT ---
@admin_bp.route('/officers', methods=['GET', 'POST'])
@role_required('admin')
def officers():
    form = OfficerForm()
    search = request.args.get('search', '').strip()

    if form.validate_on_submit():
        existing_user = User.query.filter(
            (User.username == form.username.data.strip()) | (User.email == form.email.data.strip())
        ).first()
        existing_badge = TrafficOfficer.query.filter_by(badge_number=form.badge_number.data.strip()).first()

        if existing_user:
            flash('Username or email already exists.', 'danger')
        elif existing_badge:
            flash('Officer Badge Number already registered.', 'danger')
        else:
            user = User(
                username=form.username.data.strip(),
                email=form.email.data.strip(),
                role='officer',
                full_name=form.full_name.data.strip(),
                phone=form.phone.data.strip() if form.phone.data else ''
            )
            pwd = form.password.data if form.password.data else 'officer123'
            user.set_password(pwd)
            db.session.add(user)
            db.session.flush()

            officer = TrafficOfficer(
                user_id=user.id,
                badge_number=form.badge_number.data.strip(),
                station_unit=form.station_unit.data.strip()
            )
            db.session.add(officer)
            db.session.commit()
            flash(f'Traffic Officer "{user.full_name}" registered successfully!', 'success')
            return redirect(url_for('admin.officers'))

    query = db.session.query(TrafficOfficer).join(User)
    if search:
        query = query.filter(
            (User.full_name.ilike(f'%{search}%')) |
            (User.username.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%')) |
            (TrafficOfficer.badge_number.ilike(f'%{search}%')) |
            (TrafficOfficer.station_unit.ilike(f'%{search}%'))
        )
    officers_list = query.order_by(TrafficOfficer.id.desc()).all()

    return render_template('admin/officers.html', form=form, officers=officers_list, search=search)

@admin_bp.route('/officers/edit/<int:officer_id>', methods=['POST'])
@role_required('admin')
def edit_officer(officer_id):
    officer = TrafficOfficer.query.get_or_404(officer_id)
    user = officer.user
    
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    badge_number = request.form.get('badge_number')
    station_unit = request.form.get('station_unit')
    phone = request.form.get('phone')
    password = request.form.get('password')

    if user and officer:
        user.full_name = full_name
        user.email = email
        user.phone = phone
        officer.badge_number = badge_number
        officer.station_unit = station_unit
        if password:
            user.set_password(password)
        db.session.commit()
        flash(f'Officer "{full_name}" details updated successfully!', 'success')
    return redirect(url_for('admin.officers'))

@admin_bp.route('/officers/delete/<int:officer_id>', methods=['POST'])
@role_required('admin')
def delete_officer(officer_id):
    officer = TrafficOfficer.query.get_or_404(officer_id)
    user = officer.user
    db.session.delete(user) # cascade deletes officer profile
    db.session.commit()
    flash('Traffic Officer removed successfully.', 'success')
    return redirect(url_for('admin.officers'))


# --- VEHICLE OWNERS MANAGEMENT ---
@admin_bp.route('/owners', methods=['GET', 'POST'])
@role_required('admin')
def owners():
    form = OwnerForm()
    search = request.args.get('search', '').strip()

    if form.validate_on_submit():
        existing_user = User.query.filter(
            (User.username == form.username.data.strip()) | (User.email == form.email.data.strip())
        ).first()
        existing_license = VehicleOwner.query.filter_by(license_number=form.license_number.data.strip()).first()

        if existing_user:
            flash('Username or email already exists.', 'danger')
        elif existing_license:
            flash('Driver License Number already registered.', 'danger')
        else:
            user = User(
                username=form.username.data.strip(),
                email=form.email.data.strip(),
                role='owner',
                full_name=form.full_name.data.strip(),
                phone=form.phone.data.strip()
            )
            pwd = form.password.data if form.password.data else 'owner123'
            user.set_password(pwd)
            db.session.add(user)
            db.session.flush()

            owner = VehicleOwner(
                user_id=user.id,
                license_number=form.license_number.data.strip(),
                address=form.address.data.strip() if form.address.data else ''
            )
            db.session.add(owner)
            db.session.commit()
            flash(f'Vehicle Owner "{user.full_name}" created successfully!', 'success')
            return redirect(url_for('admin.owners'))

    query = db.session.query(VehicleOwner).join(User)
    if search:
        query = query.filter(
            (User.full_name.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%')) |
            (User.phone.ilike(f'%{search}%')) |
            (VehicleOwner.license_number.ilike(f'%{search}%'))
        )
    owners_list = query.order_by(VehicleOwner.id.desc()).all()

    return render_template('admin/owners.html', form=form, owners=owners_list, search=search)

@admin_bp.route('/owners/edit/<int:owner_id>', methods=['POST'])
@role_required('admin')
def edit_owner(owner_id):
    owner = VehicleOwner.query.get_or_404(owner_id)
    user = owner.user

    user.full_name = request.form.get('full_name')
    user.email = request.form.get('email')
    user.phone = request.form.get('phone')
    owner.license_number = request.form.get('license_number')
    owner.address = request.form.get('address')
    password = request.form.get('password')
    if password:
        user.set_password(password)

    db.session.commit()
    flash(f'Vehicle Owner "{user.full_name}" updated.', 'success')
    return redirect(url_for('admin.owners'))

@admin_bp.route('/owners/delete/<int:owner_id>', methods=['POST'])
@role_required('admin')
def delete_owner(owner_id):
    owner = VehicleOwner.query.get_or_404(owner_id)
    user = owner.user
    db.session.delete(user) # cascades to owner and vehicles
    db.session.commit()
    flash('Vehicle Owner and associated records deleted.', 'success')
    return redirect(url_for('admin.owners'))


# --- VEHICLES MANAGEMENT ---
@admin_bp.route('/vehicles', methods=['GET', 'POST'])
@role_required('admin')
def vehicles():
    form = VehicleForm()
    owners_choices = VehicleOwner.query.join(User).order_by(User.full_name.asc()).all()
    form.owner_id.choices = [(o.id, f"{o.user.full_name} ({o.license_number})") for o in owners_choices]

    search = request.args.get('search', '').strip()

    if form.validate_on_submit():
        reg_num = form.registration_number.data.strip().upper()
        existing = Vehicle.query.filter_by(registration_number=reg_num).first()
        if existing:
            flash(f'Vehicle with registration number "{reg_num}" is already registered.', 'danger')
        else:
            vehicle = Vehicle(
                registration_number=reg_num,
                owner_id=form.owner_id.data,
                make=form.make.data.strip(),
                model=form.model.data.strip(),
                color=form.color.data.strip(),
                year=form.year.data,
                vehicle_type=form.vehicle_type.data
            )
            db.session.add(vehicle)
            db.session.commit()
            flash(f'Vehicle "{reg_num}" registered successfully!', 'success')
            return redirect(url_for('admin.vehicles'))

    query = Vehicle.query.join(VehicleOwner).join(User)
    if search:
        query = query.filter(
            (Vehicle.registration_number.ilike(f'%{search}%')) |
            (Vehicle.make.ilike(f'%{search}%')) |
            (Vehicle.model.ilike(f'%{search}%')) |
            (User.full_name.ilike(f'%{search}%'))
        )
    vehicles_list = query.order_by(Vehicle.id.desc()).all()

    return render_template('admin/vehicles.html', form=form, vehicles=vehicles_list, owners_choices=owners_choices, search=search)

@admin_bp.route('/vehicles/edit/<int:vehicle_id>', methods=['POST'])
@role_required('admin')
def edit_vehicle(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    vehicle.registration_number = request.form.get('registration_number').strip().upper()
    vehicle.owner_id = int(request.form.get('owner_id'))
    vehicle.make = request.form.get('make').strip()
    vehicle.model = request.form.get('model').strip()
    vehicle.color = request.form.get('color').strip()
    vehicle.year = int(request.form.get('year'))
    vehicle.vehicle_type = request.form.get('vehicle_type')

    db.session.commit()
    flash(f'Vehicle "{vehicle.registration_number}" updated.', 'success')
    return redirect(url_for('admin.vehicles'))

@admin_bp.route('/vehicles/delete/<int:vehicle_id>', methods=['POST'])
@role_required('admin')
def delete_vehicle(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    reg = vehicle.registration_number
    db.session.delete(vehicle)
    db.session.commit()
    flash(f'Vehicle "{reg}" removed.', 'success')
    return redirect(url_for('admin.vehicles'))


# --- VIOLATION CATEGORIES MANAGEMENT ---
@admin_bp.route('/categories', methods=['GET', 'POST'])
@role_required('admin')
def categories():
    form = CategoryForm()
    search = request.args.get('search', '').strip()

    if form.validate_on_submit():
        code = form.code.data.strip().upper()
        existing = ViolationCategory.query.filter_by(code=code).first()
        if existing:
            flash(f'Category code "{code}" already exists.', 'danger')
        else:
            cat = ViolationCategory(
                code=code,
                name=form.name.data.strip(),
                fine_amount=form.fine_amount.data,
                description=form.description.data.strip() if form.description.data else ''
            )
            db.session.add(cat)
            db.session.commit()
            flash(f'Violation Category "{cat.name}" added with Fine ${cat.fine_amount:.2f}.', 'success')
            return redirect(url_for('admin.categories'))

    query = ViolationCategory.query
    if search:
        query = query.filter(
            (ViolationCategory.code.ilike(f'%{search}%')) |
            (ViolationCategory.name.ilike(f'%{search}%'))
        )
    categories_list = query.order_by(ViolationCategory.code.asc()).all()

    return render_template('admin/categories.html', form=form, categories=categories_list, search=search)

@admin_bp.route('/categories/edit/<int:category_id>', methods=['POST'])
@role_required('admin')
def edit_category(category_id):
    cat = ViolationCategory.query.get_or_404(category_id)
    cat.code = request.form.get('code').strip().upper()
    cat.name = request.form.get('name').strip()
    cat.fine_amount = float(request.form.get('fine_amount'))
    cat.description = request.form.get('description', '').strip()

    db.session.commit()
    flash(f'Violation Category "{cat.name}" fine updated to ${cat.fine_amount:.2f}.', 'success')
    return redirect(url_for('admin.categories'))

@admin_bp.route('/categories/delete/<int:category_id>', methods=['POST'])
@role_required('admin')
def delete_category(category_id):
    cat = ViolationCategory.query.get_or_404(category_id)
    if cat.violations.count() > 0:
        flash(f'Cannot delete category "{cat.name}" as it is associated with existing reports.', 'danger')
    else:
        db.session.delete(cat)
        db.session.commit()
        flash('Violation Category removed.', 'success')
    return redirect(url_for('admin.categories'))


# --- VIOLATION REPORTS VIEWING ---
@admin_bp.route('/reports')
@role_required('admin')
def reports():
    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()

    query = ViolationReport.query.join(Vehicle).join(ViolationCategory)

    if search:
        query = query.filter(
            (ViolationReport.report_number.ilike(f'%{search}%')) |
            (Vehicle.registration_number.ilike(f'%{search}%')) |
            (ViolationCategory.name.ilike(f'%{search}%')) |
            (ViolationReport.location.ilike(f'%{search}%'))
        )
    if status_filter:
        query = query.filter(ViolationReport.status == status_filter)

    reports_list = query.order_by(ViolationReport.id.desc()).all()

    return render_template('admin/reports.html', reports=reports_list, search=search, status_filter=status_filter)

@admin_bp.route('/reports/update-status/<int:report_id>', methods=['POST'])
@role_required('admin')
def update_report_status(report_id):
    report = ViolationReport.query.get_or_404(report_id)
    new_status = request.form.get('status')
    if new_status in ['Pending', 'Paid', 'Disputed', 'Resolved']:
        report.status = new_status
        db.session.commit()
        flash(f'Status for report "{report.report_number}" updated to "{new_status}".', 'success')
    return redirect(url_for('admin.reports'))
