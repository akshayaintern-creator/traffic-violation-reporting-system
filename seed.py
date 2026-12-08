import os
from datetime import datetime, timedelta
from PIL import Image, ImageDraw, ImageFont
from models import db, User, TrafficOfficer, VehicleOwner, Vehicle, ViolationCategory, ViolationReport

def generate_sample_evidence_image(filename, text_lines, bg_color=(30, 41, 59)):
    """Generates realistic evidence watermark image using PIL."""
    width, height = 640, 420
    img = Image.new('RGB', (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Draw simulated camera view elements / grid lines
    draw.rectangle([20, 20, width-20, height-20], outline=(239, 68, 68), width=2)
    draw.line([(width//2 - 20, height//2), (width//2 + 20, height//2)], fill=(239, 68, 68), width=2)
    draw.line([(width//2, height//2 - 20), (width//2, height//2 + 20)], fill=(239, 68, 68), width=2)

    # Timestamp stamp
    draw.rectangle([0, height-60, width, height], fill=(15, 23, 42))

    y_text = 30
    for line in text_lines:
        draw.text((30, y_text), line, fill=(248, 250, 252))
        y_text += 25

    draw.text((30, height-40), f"TRAFFIC ENFORCEMENT CAMERA #094 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", fill=(251, 191, 36))

    upload_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads', 'violations')
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    img.save(filepath)

def populate_seed_data():
    print("Populating initial database seed records...")

    # 1. Admin User
    admin = User(
        username='admin',
        email='admin@traffic.gov',
        role='admin',
        full_name='System Administrator',
        phone='555-0100'
    )
    admin.set_password('admin123')
    db.session.add(admin)

    # 2. Traffic Officers
    officer1_user = User(
        username='officer_john',
        email='john.d@police.gov',
        role='officer',
        full_name='Officer John Doe',
        phone='555-0101'
    )
    officer1_user.set_password('officer123')
    db.session.add(officer1_user)
    db.session.flush()

    officer1 = TrafficOfficer(
        user_id=officer1_user.id,
        badge_number='OF-1042',
        station_unit='North Precinct Traffic Division'
    )
    db.session.add(officer1)

    officer2_user = User(
        username='officer_sarah',
        email='sarah.m@police.gov',
        role='officer',
        full_name='Officer Sarah Miller',
        phone='555-0102'
    )
    officer2_user.set_password('officer123')
    db.session.add(officer2_user)
    db.session.flush()

    officer2 = TrafficOfficer(
        user_id=officer2_user.id,
        badge_number='OF-2088',
        station_unit='Highway Patrol Sector 4'
    )
    db.session.add(officer2)

    # 3. Vehicle Owners
    owner1_user = User(
        username='owner_alex',
        email='alex.smith@email.com',
        role='owner',
        full_name='Alex Smith',
        phone='555-0201'
    )
    owner1_user.set_password('owner123')
    db.session.add(owner1_user)
    db.session.flush()

    owner1 = VehicleOwner(
        user_id=owner1_user.id,
        license_number='DL-98231',
        address='742 Evergreen Terrace, Springfield'
    )
    db.session.add(owner1)

    owner2_user = User(
        username='owner_maria',
        email='maria.g@email.com',
        role='owner',
        full_name='Maria Garcia',
        phone='555-0202'
    )
    owner2_user.set_password('owner123')
    db.session.add(owner2_user)
    db.session.flush()

    owner2 = VehicleOwner(
        user_id=owner2_user.id,
        license_number='DL-44321',
        address='1042 Elm Street, Metropolis'
    )
    db.session.add(owner2)

    owner3_user = User(
        username='owner_david',
        email='david.lee@email.com',
        role='owner',
        full_name='David Lee',
        phone='555-0203'
    )
    owner3_user.set_password('owner123')
    db.session.add(owner3_user)
    db.session.flush()

    owner3 = VehicleOwner(
        user_id=owner3_user.id,
        license_number='DL-77112',
        address='55 Ocean Drive, Gotham City'
    )
    db.session.add(owner3)

    db.session.flush()

    # 4. Vehicles
    v1 = Vehicle(
        registration_number='ABC-1234',
        owner_id=owner1.id,
        make='Toyota',
        model='Camry',
        color='Silver',
        year=2022,
        vehicle_type='Car'
    )
    v2 = Vehicle(
        registration_number='XYZ-9988',
        owner_id=owner1.id,
        make='Honda',
        model='Civic',
        color='Black',
        year=2021,
        vehicle_type='Car'
    )
    v3 = Vehicle(
        registration_number='TRK-5521',
        owner_id=owner2.id,
        make='Ford',
        model='F-150',
        color='Red',
        year=2023,
        vehicle_type='Truck'
    )
    v4 = Vehicle(
        registration_number='MTR-8822',
        owner_id=owner3.id,
        make='Yamaha',
        model='YZF-R6',
        color='Blue',
        year=2022,
        vehicle_type='Motorcycle'
    )
    db.session.add_all([v1, v2, v3, v4])
    db.session.flush()

    # 5. Violation Categories & Fine Amounts
    c1 = ViolationCategory(code='SPD-01', name='Overspeeding (>20mph over limit)', fine_amount=180.00, description='Exceeding posted speed limit by more than 20 miles per hour.')
    c2 = ViolationCategory(code='RL-02', name='Red Light Violation', fine_amount=250.00, description='Failing to stop at a red signal at a controlled intersection.')
    c3 = ViolationCategory(code='PRK-03', name='Illegal Parking in Fire/No-Park Zone', fine_amount=75.00, description='Parking vehicle in designated red zone or blocking fire hydrant.')
    c4 = ViolationCategory(code='DU-04', name='Reckless / Impaired Driving', fine_amount=500.00, description='Dangerous driving pattern exhibiting threat to public safety.')
    c5 = ViolationCategory(code='SEAT-05', name='Failure to Wear Seatbelt', fine_amount=100.00, description='Driver or passenger operating motor vehicle without seatbelt secured.')
    c6 = ViolationCategory(code='MOB-06', name='Distracted Driving (Cell Phone Use)', fine_amount=150.00, description='Holding or operating hand-held mobile device while driving.')
    c7 = ViolationCategory(code='REG-07', name='Expired Registration Plate', fine_amount=120.00, description='Operating vehicle with expired state registration tags.')
    db.session.add_all([c1, c2, c3, c4, c5, c6, c7])
    db.session.flush()

    # Generate sample evidence photos
    generate_sample_evidence_image("evidence_sample1.jpg", ["VIOLATION: OVERSPEEDING", "PLATE: ABC-1234", "DETECTED SPEED: 62 MPH IN 35 MPH ZONE"])
    generate_sample_evidence_image("evidence_sample2.jpg", ["VIOLATION: RED LIGHT SIGNAL", "PLATE: TRK-5521", "CROSSING INTERSECTION ON SOLID RED"])
    generate_sample_evidence_image("evidence_sample3.jpg", ["VIOLATION: ILLEGAL PARKING", "PLATE: XYZ-9988", "PARKED AT BUS STOP / NO PARKING ZONE"])

    # 6. Sample Violation Reports
    r1 = ViolationReport(
        report_number='TR-2026-00811',
        vehicle_id=v1.id,
        officer_id=officer1.id,
        category_id=c1.id,
        violation_date=(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'),
        violation_time='14:32',
        location='Main Street & 5th Avenue Intersection',
        description='Clocked at 62mph in a 35mph posted zone using LIDAR speed gun.',
        fine_amount=c1.fine_amount,
        evidence_image='evidence_sample1.jpg',
        status='Pending'
    )

    r2 = ViolationReport(
        report_number='TR-2026-00812',
        vehicle_id=v3.id,
        officer_id=officer2.id,
        category_id=c2.id,
        violation_date=(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'),
        violation_time='09:15',
        location='Grand Boulevard Corridor',
        description='Vehicle failed to brake and passed through red traffic light signal.',
        fine_amount=c2.fine_amount,
        evidence_image='evidence_sample2.jpg',
        status='Pending'
    )

    r3 = ViolationReport(
        report_number='TR-2026-00813',
        vehicle_id=v2.id,
        officer_id=officer1.id,
        category_id=c3.id,
        violation_date=(datetime.now() - timedelta(days=12)).strftime('%Y-%m-%d'),
        violation_time='18:45',
        location='Downtown Commerce Center Plaza',
        description='Parked in marked handicap/fire lane without permit.',
        fine_amount=c3.fine_amount,
        evidence_image='evidence_sample3.jpg',
        status='Paid'
    )

    db.session.add_all([r1, r2, r3])
    db.session.commit()
    print("Seed database records populated successfully!")
