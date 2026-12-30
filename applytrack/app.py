from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
import db
import hashlib
from functools import wraps

app = Flask(__name__)
app.secret_key = 'applytrack_super_secret_key_for_development'

# Ensure database is initialized
db.init_db()

# ----------------------------
# Authentication Helpers
# ----------------------------

def hash_password(email, password):
    return hashlib.sha256(f'{email}:{password}'.encode()).hexdigest()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ----------------------------
# Auth Routes
# ----------------------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm', '').strip()
        
        if not name:
            flash('Please enter your name.', 'error')
            return render_template('register.html')
        
        if not email or '@' not in email:
            flash('Please enter a valid email address.', 'error')
            return render_template('register.html')
            
        if len(password) < 8:
            flash('Password must be at least 8 characters long.', 'error')
            return render_template('register.html')
            
        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')
            
        conn = db.get_db_connection()
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone() is not None:
            conn.close()
            flash('An account with that email already exists. Please log in.', 'error')
            return redirect(url_for('login'))
        
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, hash_password(email, password))
        )
        conn.commit()
        conn.close()
        
        flash('Account created successfully! You can now log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()
        
        if user and hash_password(email, password) == user['password_hash']:
            session['user_id'] = user['id']
            session['user_email'] = user['email']
            session['user_name'] = user['name'] if user['name'] else user['email']
            flash(f'Welcome back, {session["user_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'error')
            return render_template('login.html')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))

# ----------------------------
# Main App Routes
# ----------------------------

def get_current_user_id():
    return session.get('user_id')

def get_stats():
    user_id = get_current_user_id()
    conn = db.get_db_connection()
    cursor = conn.cursor()
    
    # Get total application count for this user
    cursor.execute("SELECT COUNT(*) FROM applications WHERE user_id = ?", (user_id,))
    total = cursor.fetchone()[0]
    
    # Get status counts
    cursor.execute("SELECT status, COUNT(*) FROM applications WHERE user_id = ? GROUP BY status", (user_id,))
    status_counts = {row[0]: row[1] for row in cursor.fetchall()}
    
    applied = status_counts.get('Applied', 0)
    interview = status_counts.get('Interview', 0)
    rejected = status_counts.get('Rejected', 0)
    selected = status_counts.get('Selected', 0)
    
    # Calculate rates
    interview_rate = round((interview / total) * 100, 1) if total > 0 else 0
    success_rate = round((selected / total) * 100, 1) if total > 0 else 0
    
    # Get upcoming interviews for active applications (Applied or Interview status)
    cursor.execute("""
        SELECT a.id as app_id, a.company, a.role, a.status, a.interview_date, 
               (SELECT i.round_name 
                FROM interviews i 
                WHERE i.application_id = a.id 
                ORDER BY i.interview_date DESC, i.id DESC 
                LIMIT 1) as round_name
        FROM applications a
        WHERE a.user_id = ? AND a.status IN ('Applied', 'Interview') 
          AND a.interview_date IS NOT NULL 
          AND a.interview_date != ''
          AND date(a.interview_date) >= date('now', 'localtime')
        ORDER BY a.interview_date ASC
        LIMIT 5
    """, (user_id,))
    upcoming_interviews = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return {
        'total': total,
        'Applied': applied,
        'Interview': interview,
        'Rejected': rejected,
        'Selected': selected,
        'interview_rate': interview_rate,
        'success_rate': success_rate,
        'upcoming_interviews': upcoming_interviews
    }

@app.route('/')
@login_required
def dashboard():
    stats = get_stats()
    
    # Get recent applications for this user
    conn = db.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications WHERE user_id = ? ORDER BY id DESC LIMIT 5", (get_current_user_id(),))
    recent_apps = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return render_template('dashboard.html', stats=stats, recent_apps=recent_apps)

@app.route('/applications', methods=['GET'])
@login_required
def applications_list():
    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()
    user_id = get_current_user_id()
    
    conn = db.get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM applications WHERE user_id = ?"
    params = [user_id]
    
    if search:
        query += " AND (company LIKE ? OR role LIKE ? OR notes LIKE ?)"
        search_param = f"%{search}%"
        params.extend([search_param, search_param, search_param])
        
    if status_filter:
        query += " AND status = ?"
        params.append(status_filter)
        
    query += " ORDER BY id DESC"
    
    cursor.execute(query, params)
    apps = [dict(row) for row in cursor.fetchall()]
    
    # For each application, fetch its interview rounds
    for app in apps:
        cursor.execute("SELECT * FROM interviews WHERE application_id = ? ORDER BY interview_date ASC", (app['id'],))
        app['interviews'] = [dict(row) for row in cursor.fetchall()]
        
    conn.close()
    
    return render_template('applications.html', apps=apps, search=search, status_filter=status_filter)

@app.route('/applications/add', methods=['POST'])
@login_required
def add_application():
    company = request.form.get('company', '').strip()
    role = request.form.get('role', '').strip()
    status = request.form.get('status', 'Applied').strip()
    interview_date = request.form.get('interview_date', '').strip()
    notes = request.form.get('notes', '').strip()
    user_id = get_current_user_id()
    
    if not company or not role:
        flash('Company and Role are required!', 'error')
        return redirect(url_for('applications_list'))
        
    conn = db.get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO applications (user_id, company, role, status, interview_date, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, company, role, status, interview_date, notes))
    
    app_id = cursor.lastrowid
    
    # If an interview date is specified and status is Interview, add a default interview round
    if status == 'Interview' and interview_date:
        cursor.execute("""
            INSERT INTO interviews (application_id, round_name, interview_date, notes)
            VALUES (?, ?, ?, ?)
        """, (app_id, 'First Round', interview_date, 'Added automatically on creation'))
        
    conn.commit()
    conn.close()
    
    flash('Application added successfully!', 'success')
    return redirect(url_for('applications_list'))

def ensure_app_belongs_to_user(cursor, app_id, user_id):
    cursor.execute("SELECT user_id FROM applications WHERE id = ?", (app_id,))
    row = cursor.fetchone()
    if row is None:
        return False
    # Allow default user (id 1) or NULL user_id for legacy data to be managed by anyone? 
    # No - enforce strict ownership, but allow legacy apps (user_id is 1 for default user)
    return row[0] == user_id

@app.route('/applications/edit/<int:app_id>', methods=['POST'])
@login_required
def edit_application(app_id):
    company = request.form.get('company', '').strip()
    role = request.form.get('role', '').strip()
    status = request.form.get('status', '').strip()
    interview_date = request.form.get('interview_date', '').strip()
    notes = request.form.get('notes', '').strip()
    user_id = get_current_user_id()
    
    if not company or not role or not status:
        flash('Company, Role and Status are required!', 'error')
        return redirect(url_for('applications_list'))
        
    conn = db.get_db_connection()
    cursor = conn.cursor()
    
    if not ensure_app_belongs_to_user(cursor, app_id, user_id):
        conn.close()
        flash('You can only edit your own applications!', 'error')
        return redirect(url_for('applications_list'))
    
    cursor.execute("""
        UPDATE applications
        SET company = ?, role = ?, status = ?, interview_date = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (company, role, status, interview_date, notes, app_id))
    
    conn.commit()
    conn.close()
    
    flash('Application updated successfully!', 'success')
    return redirect(url_for('applications_list'))

@app.route('/applications/delete/<int:app_id>', methods=['POST'])
@login_required
def delete_application(app_id):
    user_id = get_current_user_id()
    conn = db.get_db_connection()
    cursor = conn.cursor()
    
    if not ensure_app_belongs_to_user(cursor, app_id, user_id):
        conn.close()
        flash('You can only delete your own applications!', 'error')
        return redirect(url_for('applications_list'))
        
    cursor.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()
    
    flash('Application deleted successfully!', 'success')
    return redirect(url_for('applications_list'))

@app.route('/applications/update_status/<int:app_id>', methods=['POST'])
@login_required
def update_status(app_id):
    data = request.get_json() or {}
    status = data.get('status', '').strip()
    user_id = get_current_user_id()
    
    if status not in ['Applied', 'Interview', 'Rejected', 'Selected']:
        return jsonify({'success': False, 'message': 'Invalid status'}), 400
        
    conn = db.get_db_connection()
    cursor = conn.cursor()
    
    if not ensure_app_belongs_to_user(cursor, app_id, user_id):
        conn.close()
        return jsonify({'success': False, 'message': 'Not authorized'}), 403
        
    cursor.execute("""
        UPDATE applications 
        SET status = ?, updated_at = CURRENT_TIMESTAMP 
        WHERE id = ?
    """, (status, app_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Status updated successfully'})

@app.route('/applications/<int:app_id>/interview/add', methods=['POST'])
@login_required
def add_interview(app_id):
    round_name = request.form.get('round_name', '').strip()
    interview_date = request.form.get('interview_date', '').strip()
    notes = request.form.get('notes', '').strip()
    user_id = get_current_user_id()
    
    if not round_name or not interview_date:
        flash('Round name and Interview date are required!', 'error')
        return redirect(url_for('applications_list'))
        
    conn = db.get_db_connection()
    cursor = conn.cursor()
    
    if not ensure_app_belongs_to_user(cursor, app_id, user_id):
        conn.close()
        flash('You can only manage your own applications!', 'error')
        return redirect(url_for('applications_list'))
        
    # Insert new interview round
    cursor.execute("""
        INSERT INTO interviews (application_id, round_name, interview_date, notes)
        VALUES (?, ?, ?, ?)
    """, (app_id, round_name, interview_date, notes))
    
    # Auto-update application status to 'Interview' if it isn't already 'Selected' or 'Rejected'
    cursor.execute("SELECT status FROM applications WHERE id = ?", (app_id,))
    current_status = cursor.fetchone()[0]
    if current_status not in ['Selected', 'Rejected', 'Interview']:
        cursor.execute("""
            UPDATE applications
            SET status = 'Interview', interview_date = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (interview_date, app_id))
    elif current_status == 'Interview':
        # Update with newest round's date
        cursor.execute("""
            UPDATE applications
            SET interview_date = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (interview_date, app_id))
        
    conn.commit()
    conn.close()
    
    flash('Interview round added successfully!', 'success')
    return redirect(url_for('applications_list'))

@app.route('/applications/<int:app_id>/interview/delete/<int:interview_id>', methods=['POST'])
@login_required
def delete_interview(app_id, interview_id):
    user_id = get_current_user_id()
    conn = db.get_db_connection()
    cursor = conn.cursor()
    
    if not ensure_app_belongs_to_user(cursor, app_id, user_id):
        conn.close()
        flash('You can only manage your own applications!', 'error')
        return redirect(url_for('applications_list'))
        
    cursor.execute("DELETE FROM interviews WHERE id = ? AND application_id = ?", (interview_id, app_id))
    conn.commit()
    conn.close()
    
    flash('Interview round deleted successfully!', 'success')
    return redirect(url_for('applications_list'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
