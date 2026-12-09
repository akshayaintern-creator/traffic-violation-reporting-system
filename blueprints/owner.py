from datetime import datetime

from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from models import db, VehicleOwner, Vehicle, ViolationReport, ViolationCategory
from forms import OwnerVehicleForm
from blueprints.auth import role_required

owner_bp = Blueprint('owner', __name__, url_prefix='/owner')

@owner_bp.route('/dashboard')
@role_required('owner')
def dashboard():
    owner_profile = current_user.owner_profile
    if not owner_profile:
        flash('Vehicle owner record not found.', 'danger')
        return redirect(url_for('auth.login'))

    my_vehicles = Vehicle.query.filter_by(owner_id=owner_profile.id).order_by(Vehicle.id.desc()).all()
    vehicle_ids = [v.id for v in my_vehicles]

    if vehicle_ids:
        my_violations = ViolationReport.query.filter(ViolationReport.vehicle_id.in_(vehicle_ids)).all()
        pending_fines = sum(v.fine_amount for v in my_violations if v.status == 'Pending')
        total_fines = sum(v.fine_amount for v in my_violations)
    else:
        my_violations = []
        pending_fines = 0.0
        total_fines = 0.0

    recent_violations = sorted(my_violations, key=lambda x: x.id, reverse=True)[:5]

    return render_template('owner/dashboard.html',
                           owner_profile=owner_profile,
                           my_vehicles=my_vehicles,
                           my_violations_count=len(my_violations),
                           pending_fines=pending_fines,
                           total_fines=total_fines,
                           recent_violations=recent_violations)


@owner_bp.route('/vehicles/register', methods=['GET', 'POST'])
@role_required('owner')
def register_vehicle():
    owner_profile = current_user.owner_profile
    if not owner_profile:
        flash('Vehicle owner record not found.', 'danger')
        return redirect(url_for('owner.dashboard'))

    form = OwnerVehicleForm()
    if form.validate_on_submit():
        reg_num = form.registration_number.data.upper()
        existing = Vehicle.query.filter(
            func.upper(Vehicle.registration_number) == reg_num
        ).first()
        if existing:
            flash(f'Vehicle with registration number "{reg_num}" is already registered.', 'danger')
        else:
            vehicle = Vehicle(
                registration_number=reg_num,
                owner_id=owner_profile.id,
                make=form.make.data,
                model=form.model.data,
                color=form.color.data,
                year=form.year.data,
                vehicle_type=form.vehicle_type.data
            )
            try:
                db.session.add(vehicle)
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash(f'Vehicle with registration number "{reg_num}" is already registered.', 'danger')
            except SQLAlchemyError:
                db.session.rollback()
                current_app.logger.exception('Failed to register vehicle %s for owner %s', reg_num, owner_profile.id)
                flash('The vehicle could not be registered due to a database error. Please try again.', 'danger')
            else:
                flash(f'Vehicle "{reg_num}" registered successfully!', 'success')
                return redirect(url_for('owner.dashboard'))

    return render_template(
        'owner/register_vehicle.html',
        form=form,
        year_max=datetime.now().year + 1
    )


@owner_bp.route('/my-violations')
@role_required('owner')
def my_violations():
    owner_profile = current_user.owner_profile
    my_vehicles = Vehicle.query.filter_by(owner_id=owner_profile.id).all()
    vehicle_ids = [v.id for v in my_vehicles]

    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()

    if not vehicle_ids:
        reports_list = []
    else:
        query = ViolationReport.query.filter(ViolationReport.vehicle_id.in_(vehicle_ids))\
                                     .join(Vehicle).join(ViolationCategory)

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

    return render_template('owner/my_violations.html',
                           reports=reports_list,
                           search=search,
                           status_filter=status_filter,
                           my_vehicles=my_vehicles)
