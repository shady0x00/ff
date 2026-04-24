import os
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, jsonify, session
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from functools import wraps
from models import db, User, BloodRequest, Donation
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'blood-donation-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bloodbank.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Blood type compatibility map (recipient -> compatible donors)
BLOOD_COMPATIBILITY = {
    'O-':  ['O-'],
    'O+':  ['O-', 'O+'],
    'A-':  ['O-', 'A-'],
    'A+':  ['O-', 'O+', 'A-', 'A+'],
    'B-':  ['O-', 'B-'],
    'B+':  ['O-', 'O+', 'B-', 'B+'],
    'AB-': ['O-', 'A-', 'B-', 'AB-'],
    'AB+': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
}

BLOOD_TYPES = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def admin_required(f):
    """Decorator to restrict routes to admin users only."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated


# ─── Page Routes ─────────────────────────────────────────────

@app.route('/')
def home():
    stats = {}
    if current_user.is_authenticated:
        stats['total_donors'] = User.query.filter_by(role='donor', profile_complete=True).count()
        stats['available_donors'] = User.query.filter_by(role='donor', is_available=True, profile_complete=True).count()
        stats['active_requests'] = BloodRequest.query.filter_by(status='active').count()
        stats['total_donations'] = Donation.query.count()
    return render_template('home.html', stats=stats)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        errors = []
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not email or '@' not in email:
            errors.append('Valid email is required.')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm:
            errors.append('Passwords do not match.')
        if User.query.filter_by(username=username).first():
            errors.append('Username already taken.')
        if User.query.filter_by(email=email).first():
            errors.append('Email already registered.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('register.html')

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash('Welcome back!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))

        flash('Invalid username or password.', 'error')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('home'))


@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('admin_panel'))

    donations = Donation.query.filter_by(donor_id=current_user.id).order_by(Donation.date.desc()).all()

    # Find matching active requests for this donor
    matching_requests = []
    if current_user.blood_type and current_user.is_available:
        all_active = BloodRequest.query.filter_by(status='active').all()
        for req in all_active:
            compatible = BLOOD_COMPATIBILITY.get(req.blood_type, [])
            if current_user.blood_type in compatible:
                matching_requests.append(req)

    return render_template('dashboard.html', donations=donations, matching_requests=matching_requests)


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name', '').strip()
        age = request.form.get('age', '')
        current_user.age = int(age) if age.isdigit() else None
        current_user.blood_type = request.form.get('blood_type', '')
        current_user.location = request.form.get('location', '').strip()
        current_user.phone = request.form.get('phone', '').strip()
        current_user.is_available = request.form.get('is_available') == 'on'

        if current_user.full_name and current_user.blood_type and current_user.location:
            current_user.profile_complete = True

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('profile.html', blood_types=BLOOD_TYPES)


@app.route('/donors')
@login_required
def donors():
    return render_template('donors.html', blood_types=BLOOD_TYPES)


@app.route('/requests')
@login_required
def blood_requests():
    return render_template('requests.html', blood_types=BLOOD_TYPES)


@app.route('/admin')
@login_required
@admin_required
def admin_panel():
    return render_template('admin.html')


# ─── API Routes ──────────────────────────────────────────────

@app.route('/api/donors')
@login_required
def api_donors():
    blood_type = request.args.get('blood_type', '')
    location = request.args.get('location', '').strip().lower()

    query = User.query.filter_by(role='donor', profile_complete=True)

    if blood_type:
        query = query.filter_by(blood_type=blood_type)
    if location:
        query = query.filter(User.location.ilike(f'%{location}%'))

    donors = query.order_by(User.created_at.desc()).all()
    return jsonify([d.to_dict() for d in donors])


@app.route('/api/requests', methods=['GET'])
@login_required
def api_get_requests():
    status = request.args.get('status', 'active')
    query = BloodRequest.query

    if status != 'all':
        query = query.filter_by(status=status)

    reqs = query.order_by(BloodRequest.created_at.desc()).all()
    return jsonify([r.to_dict() for r in reqs])


@app.route('/api/requests', methods=['POST'])
@login_required
def api_create_request():
    data = request.get_json()

    errors = []
    if not data.get('patient_name'):
        errors.append('Patient name is required.')
    if not data.get('blood_type') or data['blood_type'] not in BLOOD_TYPES:
        errors.append('Valid blood type is required.')
    if not data.get('hospital'):
        errors.append('Hospital name is required.')
    if not data.get('location'):
        errors.append('Location is required.')
    if not data.get('contact_phone'):
        errors.append('Contact phone is required.')

    if errors:
        return jsonify({'error': errors}), 400

    blood_req = BloodRequest(
        requester_id=current_user.id,
        patient_name=data['patient_name'],
        blood_type=data['blood_type'],
        units_needed=int(data.get('units_needed', 1)),
        hospital=data['hospital'],
        location=data['location'],
        urgency=data.get('urgency', 'normal'),
        contact_phone=data['contact_phone'],
        contact_email=data.get('contact_email', ''),
        notes=data.get('notes', ''),
    )

    db.session.add(blood_req)
    db.session.commit()

    return jsonify({'message': 'Blood request created.', 'request': blood_req.to_dict()}), 201


@app.route('/api/requests/<int:req_id>/match')
@login_required
def api_match_donors(req_id):
    """Find compatible donors for a blood request."""
    blood_req = BloodRequest.query.get_or_404(req_id)
    compatible_types = BLOOD_COMPATIBILITY.get(blood_req.blood_type, [])

    query = User.query.filter(
        User.role == 'donor',
        User.profile_complete == True,
        User.is_available == True,
        User.blood_type.in_(compatible_types)
    )

    if blood_req.location:
        location_matches = query.filter(User.location.ilike(f'%{blood_req.location}%')).all()
        other_matches = query.filter(~User.location.ilike(f'%{blood_req.location}%')).all()
        donors = location_matches + other_matches
    else:
        donors = query.all()

    return jsonify([d.to_dict() for d in donors])


@app.route('/api/requests/<int:req_id>/fulfill', methods=['POST'])
@login_required
def api_fulfill_request(req_id):
    blood_req = BloodRequest.query.get_or_404(req_id)

    donation = Donation(
        donor_id=current_user.id,
        request_id=req_id,
        blood_type=current_user.blood_type,
        units=1,
        hospital=blood_req.hospital,
    )
    db.session.add(donation)

    fulfilled_units = Donation.query.filter_by(request_id=req_id).count() + 1
    if fulfilled_units >= blood_req.units_needed:
        blood_req.status = 'fulfilled'

    db.session.commit()
    return jsonify({'message': 'Thank you for your donation!'})


@app.route('/api/toggle-availability', methods=['POST'])
@login_required
def api_toggle_availability():
    current_user.is_available = not current_user.is_available
    db.session.commit()
    return jsonify({'is_available': current_user.is_available})


# ─── Admin API ───────────────────────────────────────────────

@app.route('/api/admin/stats')
@login_required
@admin_required
def api_admin_stats():
    return jsonify({
        'total_users': User.query.count(),
        'total_donors': User.query.filter_by(role='donor').count(),
        'active_requests': BloodRequest.query.filter_by(status='active').count(),
        'total_donations': Donation.query.count(),
        'fulfilled_requests': BloodRequest.query.filter_by(status='fulfilled').count(),
    })


@app.route('/api/admin/users')
@login_required
@admin_required
def api_admin_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify([u.to_dict() for u in users])


@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@login_required
@admin_required
def api_admin_delete_user(user_id):
    if user_id == current_user.id:
        return jsonify({'error': 'Cannot delete yourself.'}), 400

    user = User.query.get_or_404(user_id)
    Donation.query.filter_by(donor_id=user_id).delete()
    BloodRequest.query.filter_by(requester_id=user_id).delete()
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': f'User {user.username} deleted.'})


@app.route('/api/admin/requests/<int:req_id>', methods=['DELETE'])
@login_required
@admin_required
def api_admin_delete_request(req_id):
    blood_req = BloodRequest.query.get_or_404(req_id)
    Donation.query.filter_by(request_id=req_id).delete()
    db.session.delete(blood_req)
    db.session.commit()
    return jsonify({'message': 'Request deleted.'})


# ─── Database Seeding ────────────────────────────────────────

def seed_database():
    """Populate the database with example test data."""
    if User.query.first():
        return

    admin = User(username='admin', email='admin@bloodbank.com', role='admin',
                 full_name='System Admin', profile_complete=True)
    admin.set_password('admin123')
    db.session.add(admin)

    test_donors = [
        {'username': 'ahmed_m', 'email': 'ahmed@test.com', 'full_name': 'Ahmed Mohamed',
         'age': 28, 'blood_type': 'A+', 'location': 'Cairo', 'phone': '+20 100 123 4567'},
        {'username': 'sara_k', 'email': 'sara@test.com', 'full_name': 'Sara Khalil',
         'age': 32, 'blood_type': 'O-', 'location': 'Alexandria', 'phone': '+20 101 234 5678'},
        {'username': 'omar_h', 'email': 'omar@test.com', 'full_name': 'Omar Hassan',
         'age': 25, 'blood_type': 'B+', 'location': 'Cairo', 'phone': '+20 102 345 6789'},
        {'username': 'fatima_a', 'email': 'fatima@test.com', 'full_name': 'Fatima Ali',
         'age': 30, 'blood_type': 'AB+', 'location': 'Giza', 'phone': '+20 103 456 7890'},
        {'username': 'youssef_s', 'email': 'youssef@test.com', 'full_name': 'Youssef Said',
         'age': 27, 'blood_type': 'O+', 'location': 'Cairo', 'phone': '+20 104 567 8901'},
        {'username': 'layla_n', 'email': 'layla@test.com', 'full_name': 'Layla Nasser',
         'age': 35, 'blood_type': 'A-', 'location': 'Mansoura', 'phone': '+20 105 678 9012'},
    ]

    for d in test_donors:
        user = User(
            username=d['username'], email=d['email'], full_name=d['full_name'],
            age=d['age'], blood_type=d['blood_type'], location=d['location'],
            phone=d['phone'], is_available=True, profile_complete=True
        )
        user.set_password('password123')
        db.session.add(user)

    db.session.commit()

    # Seed some blood requests
    ahmed = User.query.filter_by(username='ahmed_m').first()
    fatima = User.query.filter_by(username='fatima_a').first()

    requests_data = [
        {'requester_id': ahmed.id, 'patient_name': 'Karim Fawzy', 'blood_type': 'A+',
         'units_needed': 2, 'hospital': 'Cairo University Hospital', 'location': 'Cairo',
         'urgency': 'urgent', 'contact_phone': '+20 100 123 4567', 'notes': 'Surgery scheduled for next week.'},
        {'requester_id': fatima.id, 'patient_name': 'Mona Ibrahim', 'blood_type': 'O-',
         'units_needed': 3, 'hospital': 'Ain Shams Hospital', 'location': 'Cairo',
         'urgency': 'critical', 'contact_phone': '+20 103 456 7890', 'notes': 'Emergency transfusion needed.'},
        {'requester_id': ahmed.id, 'patient_name': 'Hassan Yousry', 'blood_type': 'B+',
         'units_needed': 1, 'hospital': 'Alexandria General', 'location': 'Alexandria',
         'urgency': 'normal', 'contact_phone': '+20 100 123 4567'},
    ]

    for r in requests_data:
        br = BloodRequest(**r)
        db.session.add(br)

    # Seed a donation record
    sara = User.query.filter_by(username='sara_k').first()
    donation = Donation(donor_id=sara.id, blood_type='O-', units=1, hospital='Ain Shams Hospital')
    db.session.add(donation)

    db.session.commit()


# ─── App Initialization ──────────────────────────────────────

with app.app_context():
    db.create_all()
    seed_database()

if __name__ == '__main__':
    # Port 5001 used to avoid conflict with macOS AirPlay Receiver on port 5000
    app.run(debug=True, host='0.0.0.0', port=5001)
