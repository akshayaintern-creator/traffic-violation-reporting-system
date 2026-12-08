import os
import uuid
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Vehicle, VehicleOwner, ViolationCategory, ViolationReport, TrafficOfficer, User
from forms import ViolationReportForm
from blueprints.auth import role_required

officer_bp = Blueprint('officer', __name__, url_prefix='/officer')

@officer_bp.route('/dashboard')
@role_required('officer')
def dashboard():
    officer_profile = current_user.officer_profile
    if not officer_profile:
        flash('Officer profile record not found.', 'danger')
        return redirect(url_for('auth.login'))

    my_reports_count = ViolationReport.query.filter_by(officer_id=officer_profile.id).count()
    recent_reports = ViolationReport.query.filter_by(officer_id=officer_profile.id)\
                                           .order_by(ViolationReport.id.desc()).limit(5).all()

    return render_template('officer/dashboard.html',
                           officer_profile=officer_profile,
                           my_reports_count=my_reports_count,
                           recent_reports=recent_reports)


@officer_bp.route('/api/vehicle-lookup/<reg_no>')
@role_required('officer', 'admin')
def vehicle_lookup(reg_no):
    reg_clean = reg_no.strip().upper()
    vehicle = Vehicle.query.filter_by(registration_number=reg_clean).first()
    if not vehicle:
        return jsonify({'found': False, 'message': f'No vehicle found with registration plate "{reg_clean}".'}), 404

    owner = vehicle.owner
    user = owner.user if owner else None

    return jsonify({
        'found': True,
        'vehicle': {
            'id': vehicle.id,
            'registration_number': vehicle.registration_number,
            'make': vehicle.make,
            'model': vehicle.model,
            'color': vehicle.color,
            'year': vehicle.year,
            'type': vehicle.vehicle_type
        },
        'owner': {
            'name': user.full_name if user else 'N/A',
            'license_number': owner.license_number if owner else 'N/A',
            'phone': user.phone if user else 'N/A',
            'email': user.email if user else 'N/A'
        }
    })


@officer_bp.route('/api/category-lookup/<int:cat_id>')
@role_required('officer', 'admin')
def category_lookup(cat_id):
    category = ViolationCategory.query.get(cat_id)
    if not category:
        return jsonify({'found': False, 'message': 'Category not found'}), 404

    return jsonify({
        'found': True,
        'code': category.code,
        'name': category.name,
        'fine_amount': category.fine_amount,
        'description': category.description
    })


@officer_bp.route('/register-violation', methods=['GET', 'POST'])
@role_required('officer')
def register_violation():
    form = ViolationReportForm()
    categories = ViolationCategory.query.order_by(ViolationCategory.name.asc()).all()
    form.category_id.choices = [(c.id, f"{c.name} (${c.fine_amount:.2f})") for c in categories]

    if form.validate_on_submit():
        reg_num = form.registration_number.data.strip().upper()
        vehicle = Vehicle.query.filter_by(registration_number=reg_num).first()

        if not vehicle:
            flash(f'Vehicle "{reg_num}" not found in database. Please verify registration number.', 'danger')
            return render_template('officer/register_violation.html', form=form, categories=categories)

        category = ViolationCategory.query.get(form.category_id.data)
        if not category:
            flash('Invalid violation category selected.', 'danger')
            return render_template('officer/register_violation.html', form=form, categories=categories)

        officer_profile = current_user.officer_profile

        # Handle evidence image upload
        filename = None
        if form.evidence_image.data:
            file = form.evidence_image.data
            ext = os.path.splitext(file.filename)[1].lower()
            filename = f"evidence_{uuid.uuid4().hex[:10]}{ext}"
            upload_dir = current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_dir, exist_ok=True)
            filepath = os.path.join(upload_dir, filename)
            file.save(filepath)

        # Generate unique report number e.g. TR-2026-8921
        report_num = f"TR-{datetime.now().strftime('%Y')}-{uuid.uuid4().hex[:6].upper()}"

        report = ViolationReport(
            report_number=report_num,
            vehicle_id=vehicle.id,
            officer_id=officer_profile.id,
            category_id=category.id,
            violation_date=form.violation_date.data.strip(),
            violation_time=form.violation_time.data.strip(),
            location=form.location.data.strip(),
            description=form.description.data.strip() if form.description.data else '',
            fine_amount=category.fine_amount,
            evidence_image=filename,
            status='Pending'
        )

        db.session.add(report)
        db.session.commit()

        flash(f'Traffic Violation Report #{report_num} filed successfully for vehicle {reg_num}!', 'success')
        return redirect(url_for('officer.my_reports'))

    # Pre-fill date and time defaults
    now = datetime.now()
    if not form.violation_date.data:
        form.violation_date.data = now.strftime('%Y-%m-%d')
    if not form.violation_time.data:
        form.violation_time.data = now.strftime('%H:%M')

    return render_template('officer/register_violation.html', form=form, categories=categories)


@officer_bp.route('/my-reports')
@role_required('officer')
def my_reports():
    officer_profile = current_user.officer_profile
    search = request.args.get('search', '').strip()

    query = ViolationReport.query.filter_by(officer_id=officer_profile.id)\
                                 .join(Vehicle).join(ViolationCategory)

    if search:
        query = query.filter(
            (ViolationReport.report_number.ilike(f'%{search}%')) |
            (Vehicle.registration_number.ilike(f'%{search}%')) |
            (ViolationCategory.name.ilike(f'%{search}%')) |
            (ViolationReport.location.ilike(f'%{search}%'))
        )

    reports_list = query.order_by(ViolationReport.id.desc()).all()

    return render_template('officer/my_reports.html', reports=reports_list, search=search)
