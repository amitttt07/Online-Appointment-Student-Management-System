from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import Error
from functools import wraps
from datetime import datetime, date
import re
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Database connection helper
def get_db_connection():
    """Create and return database connection"""
    try:
        conn = mysql.connector.connect(**Config.get_db_config())
        return conn
    except Error as e:
        print(f"Database connection error: {e}")
        return None

# Database query helper
def execute_query(query, params=None, fetch=False, fetch_one=False):
    """Execute database query with error handling"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch_one:
            result = cursor.fetchone()
        elif fetch:
            result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.lastrowid
        
        cursor.close()
        conn.close()
        return result
    except Error as e:
        print(f"Query error: {e}")
        if conn:
            conn.close()
        return None

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Admin required decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Validation helpers
def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    return len(password) >= Config.PASSWORD_MIN_LENGTH

# Activity logging
def log_activity(action, description=None):
    """Log user activity"""
    user_id = session.get('user_id')
    ip_address = request.remote_addr
    query = "INSERT INTO activity_log (user_id, action, description, ip_address) VALUES (%s, %s, %s, %s)"
    execute_query(query, (user_id, action, description, ip_address))

# Routes
@app.route('/')
def index():
    """Landing page - redirect based on login status"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        
        # Validation
        if not all([username, email, password, full_name]):
            flash('All required fields must be filled.', 'danger')
            return render_template('register.html')
        
        if not validate_email(email):
            flash('Invalid email format.', 'danger')
            return render_template('register.html')
        
        if not validate_password(password):
            flash(f'Password must be at least {Config.PASSWORD_MIN_LENGTH} characters.', 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')
        
        # Check if username or email exists
        existing_user = execute_query(
            "SELECT id FROM users WHERE username = %s OR email = %s",
            (username, email),
            fetch_one=True
        )
        
        if existing_user:
            flash('Username or email already exists.', 'danger')
            return render_template('register.html')
        
        # Create user
        password_hash = generate_password_hash(password, method=Config.PASSWORD_HASH_METHOD)
        query = """
            INSERT INTO users (username, email, password_hash, full_name, phone, role)
            VALUES (%s, %s, %s, %s, %s, 'user')
        """
        user_id = execute_query(query, (username, email, password_hash, full_name, phone))
        
        if user_id:
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'danger')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Please enter username and password.', 'danger')
            return render_template('login.html')
        
        # Get user
        user = execute_query(
            "SELECT * FROM users WHERE username = %s AND is_active = TRUE",
            (username,),
            fetch_one=True
        )
        
        if user and check_password_hash(user['password_hash'], password):
            # Set session
            session.permanent = True
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            
            log_activity('login', 'User logged in')
            flash(f'Welcome back, {user["full_name"]}!', 'success')
            
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    log_activity('logout', 'User logged out')
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    user_id = session['user_id']
    role = session['role']
    
    if role == 'admin':
        # Admin statistics
        stats = {
            'total_users': execute_query("SELECT COUNT(*) as count FROM users", fetch_one=True)['count'],
            'total_appointments': execute_query("SELECT COUNT(*) as count FROM appointments", fetch_one=True)['count'],
            'pending_appointments': execute_query(
                "SELECT COUNT(*) as count FROM appointments WHERE status = 'pending'",
                fetch_one=True
            )['count'],
            'recent_activities': execute_query(
                "SELECT a.*, u.username FROM activity_log a LEFT JOIN users u ON a.user_id = u.id ORDER BY a.created_at DESC LIMIT 10",
                fetch=True
            )
        }
        return render_template('admin.html', stats=stats)
    else:
        # User statistics
        appointments = execute_query(
            "SELECT * FROM appointments WHERE user_id = %s ORDER BY appointment_date DESC, appointment_time DESC LIMIT 5",
            (user_id,),
            fetch=True
        )
        
        # Convert timedelta to string
        if appointments:
            for appointment in appointments:
                if hasattr(appointment['appointment_time'], 'total_seconds'):
                    total_seconds = int(appointment['appointment_time'].total_seconds())
                    hours = total_seconds // 3600
                    minutes = (total_seconds % 3600) // 60
                    appointment['appointment_time'] = f"{hours:02d}:{minutes:02d}"
        
        stats = {
            'total_appointments': execute_query(
                "SELECT COUNT(*) as count FROM appointments WHERE user_id = %s",
                (user_id,),
                fetch_one=True
            )['count'],
            'pending_appointments': execute_query(
                "SELECT COUNT(*) as count FROM appointments WHERE user_id = %s AND status = 'pending'",
                (user_id,),
                fetch_one=True
            )['count'],
            'approved_appointments': execute_query(
                "SELECT COUNT(*) as count FROM appointments WHERE user_id = %s AND status = 'approved'",
                (user_id,),
                fetch_one=True
            )['count']
        }
        
        return render_template('dashboard.html', appointments=appointments, stats=stats)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management"""
    user_id = session['user_id']
    
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        
        # Validate
        if not full_name or not email:
            flash('Name and email are required.', 'danger')
            return redirect(url_for('profile'))
        
        if not validate_email(email):
            flash('Invalid email format.', 'danger')
            return redirect(url_for('profile'))
        
        # Check if email is already used by another user
        existing = execute_query(
            "SELECT id FROM users WHERE email = %s AND id != %s",
            (email, user_id),
            fetch_one=True
        )
        
        if existing:
            flash('Email already in use by another account.', 'danger')
            return redirect(url_for('profile'))
        
        # Update basic info
        query = "UPDATE users SET full_name = %s, email = %s, phone = %s WHERE id = %s"
        execute_query(query, (full_name, email, phone, user_id))
        
        # Update password if provided
        if current_password and new_password:
            user = execute_query("SELECT password_hash FROM users WHERE id = %s", (user_id,), fetch_one=True)
            
            if check_password_hash(user['password_hash'], current_password):
                if validate_password(new_password):
                    new_hash = generate_password_hash(new_password, method=Config.PASSWORD_HASH_METHOD)
                    execute_query("UPDATE users SET password_hash = %s WHERE id = %s", (new_hash, user_id))
                    flash('Profile and password updated successfully!', 'success')
                else:
                    flash(f'New password must be at least {Config.PASSWORD_MIN_LENGTH} characters.', 'danger')
            else:
                flash('Current password is incorrect.', 'danger')
        else:
            flash('Profile updated successfully!', 'success')
        
        session['full_name'] = full_name
        log_activity('profile_update', 'User updated profile')
        return redirect(url_for('profile'))
    
    user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch_one=True)
    return render_template('profile.html', user=user)

@app.route('/appointments', methods=['GET'])
@login_required
def appointments():
    """View all appointments"""
    user_id = session['user_id']
    role = session['role']
    
    if role == 'admin':
        # Admin sees all appointments
        appointments_list = execute_query("""
            SELECT a.*, u.username, u.full_name 
            FROM appointments a 
            JOIN users u ON a.user_id = u.id 
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
        """, fetch=True)
    else:
        # User sees only their appointments
        appointments_list = execute_query(
            "SELECT * FROM appointments WHERE user_id = %s ORDER BY appointment_date DESC, appointment_time DESC",
            (user_id,),
            fetch=True
        )
    
    # Convert timedelta to string for JSON serialization
    if appointments_list:
        for appointment in appointments_list:
            if hasattr(appointment['appointment_time'], 'total_seconds'):
                # Convert timedelta to HH:MM:SS format
                total_seconds = int(appointment['appointment_time'].total_seconds())
                hours = total_seconds // 3600
                minutes = (total_seconds % 3600) // 60
                seconds = total_seconds % 60
                appointment['appointment_time'] = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    return render_template('appointments.html', appointments=appointments_list)

@app.route('/appointments/create', methods=['POST'])
@login_required
def create_appointment():
    """Create new appointment"""
    user_id = session['user_id']
    
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    appointment_with = request.form.get('appointment_with', '').strip()
    appointment_date = request.form.get('appointment_date')
    appointment_time = request.form.get('appointment_time')
    
    if not all([title, appointment_with, appointment_date, appointment_time]):
        flash('Title, teacher/staff name, date, and time are required.', 'danger')
        return redirect(url_for('appointments'))
    
    # Validate date is not in the past
    try:
        appt_date = datetime.strptime(appointment_date, '%Y-%m-%d').date()
        if appt_date < date.today():
            flash('Appointment date cannot be in the past.', 'danger')
            return redirect(url_for('appointments'))
    except ValueError:
        flash('Invalid date format.', 'danger')
        return redirect(url_for('appointments'))
    
    query = """
        INSERT INTO appointments (user_id, title, description, appointment_with, appointment_date, appointment_time, status)
        VALUES (%s, %s, %s, %s, %s, %s, 'pending')
    """
    
    result = execute_query(query, (user_id, title, description, appointment_with, appointment_date, appointment_time))
    
    if result:
        log_activity('appointment_created', f'Created appointment with {appointment_with}: {title}')
        flash(f'Appointment request sent to {appointment_with}!', 'success')
    else:
        flash('Failed to create appointment.', 'danger')
    
    return redirect(url_for('appointments'))

@app.route('/appointments/<int:appointment_id>/update', methods=['POST'])
@login_required
def update_appointment(appointment_id):
    """Update appointment (user or admin)"""
    user_id = session['user_id']
    role = session['role']
    
    # Get appointment
    if role == 'admin':
        appointment = execute_query(
            "SELECT * FROM appointments WHERE id = %s",
            (appointment_id,),
            fetch_one=True
        )
    else:
        appointment = execute_query(
            "SELECT * FROM appointments WHERE id = %s AND user_id = %s",
            (appointment_id, user_id),
            fetch_one=True
        )
    
    if not appointment:
        flash('Appointment not found.', 'danger')
        return redirect(url_for('appointments'))
    
    if role == 'admin':
        # Admin can update status and notes
        status = request.form.get('status')
        admin_notes = request.form.get('admin_notes', '').strip()
        
        query = "UPDATE appointments SET status = %s, admin_notes = %s WHERE id = %s"
        execute_query(query, (status, admin_notes, appointment_id))
        log_activity('appointment_updated', f'Updated appointment #{appointment_id} status to {status}')
        flash('Appointment updated successfully!', 'success')
    else:
        # User can only update if pending
        if appointment['status'] != 'pending':
            flash('Cannot update non-pending appointment.', 'danger')
            return redirect(url_for('appointments'))
        
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        appointment_date = request.form.get('appointment_date')
        appointment_time = request.form.get('appointment_time')
        
        query = "UPDATE appointments SET title = %s, description = %s, appointment_date = %s, appointment_time = %s WHERE id = %s"
        execute_query(query, (title, description, appointment_date, appointment_time, appointment_id))
        log_activity('appointment_updated', f'Updated appointment #{appointment_id}')
        flash('Appointment updated successfully!', 'success')
    
    return redirect(url_for('appointments'))

@app.route('/appointments/<int:appointment_id>/delete', methods=['POST'])
@login_required
def delete_appointment(appointment_id):
    """Delete appointment"""
    user_id = session['user_id']
    role = session['role']
    
    # Verify ownership or admin
    if role == 'admin':
        appointment = execute_query("SELECT * FROM appointments WHERE id = %s", (appointment_id,), fetch_one=True)
    else:
        appointment = execute_query(
            "SELECT * FROM appointments WHERE id = %s AND user_id = %s",
            (appointment_id, user_id),
            fetch_one=True
        )
    
    if not appointment:
        flash('Appointment not found.', 'danger')
        return redirect(url_for('appointments'))
    
    execute_query("DELETE FROM appointments WHERE id = %s", (appointment_id,))
    log_activity('appointment_deleted', f'Deleted appointment #{appointment_id}')
    flash('Appointment deleted successfully!', 'success')
    
    return redirect(url_for('appointments'))

@app.route('/admin/users')
@admin_required
def admin_users():
    """Admin: View all users"""
    users = execute_query("SELECT * FROM users ORDER BY created_at DESC", fetch=True)
    return render_template('admin.html', users=users, view='users')

@app.route('/admin/users/<int:user_id>/toggle', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    """Admin: Activate/deactivate user"""
    user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch_one=True)
    
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('admin_users'))
    
    if user['role'] == 'admin':
        flash('Cannot deactivate admin users.', 'danger')
        return redirect(url_for('admin_users'))
    
    new_status = not user['is_active']
    execute_query("UPDATE users SET is_active = %s WHERE id = %s", (new_status, user_id))
    
    status_text = 'activated' if new_status else 'deactivated'
    log_activity('user_status_changed', f'{status_text.capitalize()} user: {user["username"]}')
    flash(f'User {status_text} successfully!', 'success')
    
    return redirect(url_for('admin_users'))

if __name__ == '__main__':
    app.run()
