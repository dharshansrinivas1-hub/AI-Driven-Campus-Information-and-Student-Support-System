from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
import os
from models.db import execute_query
from utils.helpers import (
    hash_password, verify_password, validate_password_strength, 
    validate_email, sanitize_input, save_profile_pic
)

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handles student registration."""
    if 'user_id' in session:
        return redirect(url_for('student.dashboard'))
        
    if request.method == 'POST':
        name = sanitize_input(request.form.get('name'))
        email = sanitize_input(request.form.get('email')).lower()
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        roll_number = sanitize_input(request.form.get('roll_number'))
        department = sanitize_input(request.form.get('department'))
        
        # Validations
        if not name or not email or not password or not confirm_password:
            flash("All fields are required.", "danger")
            return render_template('login.html', active_tab='register')
            
        if not validate_email(email):
            flash("Please enter a valid email address.", "danger")
            return render_template('login.html', active_tab='register')
            
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('login.html', active_tab='register')
            
        is_strong, message = validate_password_strength(password)
        if not is_strong:
            flash(message, "danger")
            return render_template('login.html', active_tab='register')
            
        # Check if email already exists in users or admins
        try:
            user_exists = execute_query("SELECT id FROM users WHERE email = %s", (email,))
            admin_exists = execute_query("SELECT id FROM admins WHERE email = %s", (email,))
            if user_exists or admin_exists:
                flash("Email is already registered.", "danger")
                return render_template('login.html', active_tab='register')
                
            # Create user
            hashed = hash_password(password)
            default_pic = 'default_avatar.png'
            
            execute_query(
                "INSERT INTO users (name, email, password, roll_number, department, profile_pic) VALUES (%s, %s, %s, %s, %s, %s)",
                (name, email, hashed, roll_number, department, default_pic),
                commit=True
            )
            execute_query(
                "UPDATE users SET user_id = id, password_hash = password WHERE user_id IS NULL",
                commit=True
            )
            flash("Registration successful! You can now log in.", "success")
            return redirect(url_for('auth.login'))
        except Exception as e:
            flash(f"An error occurred: {str(e)}", "danger")
            
    return render_template('login.html', active_tab='register')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handles student and admin logins."""
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('student.dashboard'))
        
    if request.method == 'POST':
        email = sanitize_input(request.form.get('email')).lower()
        password = request.form.get('password')
        
        if not email or not password:
            flash("Please provide both email and password.", "danger")
            return render_template('login.html', active_tab='login')
            
        try:
            # Check Admin table first
            admin = execute_query("SELECT * FROM admins WHERE email = %s", (email,))
            if admin:
                if verify_password(admin[0]['password'], password):
                    session['user_id'] = admin[0]['id']
                    session['name'] = admin[0]['name']
                    session['user_name'] = admin[0]['name']
                    session['email'] = admin[0]['email']
                    session['role'] = 'admin'
                    session['user_role'] = 'admin'
                    flash("Logged in successfully as Admin.", "success")
                    return redirect(url_for('admin.dashboard'))
                else:
                    flash("Invalid email or password.", "danger")
                    return render_template('login.html', active_tab='login')
            
            # Check Students (users) table
            user = execute_query("SELECT * FROM users WHERE email = %s", (email,))
            if user:
                if verify_password(user[0]['password'], password):
                    session['user_id'] = user[0]['id']
                    session['name'] = user[0]['name']
                    session['user_name'] = user[0]['name']
                    session['email'] = user[0]['email']
                    session['role'] = 'student'
                    session['user_role'] = 'student'
                    session['profile_pic'] = user[0]['profile_pic'] or 'default_avatar.png'
                    flash("Logged in successfully.", "success")
                    return redirect(url_for('student.dashboard'))
                else:
                    flash("Invalid email or password.", "danger")
                    return render_template('login.html', active_tab='login')
            
            flash("Account not found with this email.", "danger")
        except Exception as e:
            flash(f"Database error: {str(e)}", "danger")
            
    return render_template('login.html', active_tab='login')

@auth_bp.route('/logout')
def logout():
    """Clears the session and logs the user out."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('auth.login'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Generates a secure password reset token and saves it in the database."""
    import secrets
    from datetime import datetime, timedelta
    
    if request.method == 'POST':
        email = sanitize_input(request.form.get('email')).lower()
        
        if not email:
            flash("Registered email address is required.", "danger")
            return render_template('login.html', active_tab='forgot')
            
        try:
            # Locate student (user)
            student = execute_query("SELECT id FROM users WHERE email = %s", (email,))
            if not student:
                # Check admin for notification purposes
                admin = execute_query("SELECT id FROM admins WHERE email = %s", (email,))
                if admin:
                    flash("Admin password reset is restricted to console logs for security.", "warning")
                    return render_template('login.html', active_tab='forgot')
                
                flash("Email is not registered in our system.", "danger")
                return render_template('login.html', active_tab='forgot')
            
            user_id = student[0]['id']
            
            # Generate a secure token code (uppercase hex for manual entry convenience)
            token = secrets.token_hex(8).upper()
            expires_at = datetime.now() + timedelta(minutes=15)
            
            # Clear old tokens for this user
            execute_query("DELETE FROM password_reset_tokens WHERE user_id = %s", (user_id,), commit=True)
            
            # Save new token
            execute_query(
                "INSERT INTO password_reset_tokens (user_id, token, expires_at) VALUES (%s, %s, %s)",
                (user_id, token, expires_at),
                commit=True
            )
            
            # Mock secure delivery link / print to console
            reset_url = url_for('auth.reset_password', token=token, _external=True)
            current_app.logger.info(f"MOCK EMAIL SENT: Password Reset Token Code for {email}: {token} (URL: {reset_url})")
            
            # Flash success message containing the token code
            flash(f'A reset token has been generated. <br><strong>Reset Token Code:</strong> <code>{token}</code>. <br>Please enter it in Step 2 below or click <a href="{reset_url}" class="alert-link">here to reset directly</a>.', "success")
            return redirect(url_for('auth.login', active_tab='forgot'))
            
        except Exception as e:
            flash(f"Error requesting password reset: {str(e)}", "danger")
            
    return render_template('login.html', active_tab='forgot')

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Validates the reset token link and lets the user update their password."""
    token = request.args.get('token') or request.form.get('token')
    
    if not token:
        flash("Password reset token is missing.", "danger")
        return redirect(url_for('auth.login'))
        
    try:
        from datetime import datetime
        # Validate token against password_reset_tokens database table
        records = execute_query("SELECT * FROM password_reset_tokens WHERE token = %s", (token,))
        if not records:
            flash("The reset link is invalid or has already been used.", "danger")
            return redirect(url_for('auth.login', active_tab='forgot'))
            
        token_record = records[0]
        # Check if expired
        if datetime.now() > token_record['expires_at']:
            execute_query("DELETE FROM password_reset_tokens WHERE token_id = %s", (token_record['token_id'],), commit=True)
            flash("The reset link has expired. Please request a new one.", "danger")
            return redirect(url_for('auth.login', active_tab='forgot'))
            
        user_id = token_record['user_id']
        
        if request.method == 'POST':
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            if not new_password or not confirm_password:
                flash("All password fields are required.", "danger")
                return render_template('reset_password.html', token=token)
                
            if new_password != confirm_password:
                flash("Passwords do not match.", "danger")
                return render_template('reset_password.html', token=token)
                
            is_strong, message = validate_password_strength(new_password)
            if not is_strong:
                flash(message, "danger")
                return render_template('reset_password.html', token=token)
                
            hashed = hash_password(new_password)
            
            # Update user password and password_hash
            execute_query("UPDATE users SET password = %s, password_hash = %s WHERE id = %s", (hashed, hashed, user_id), commit=True)
            
            # Clear token
            execute_query("DELETE FROM password_reset_tokens WHERE token_id = %s", (token_record['token_id'],), commit=True)
            
            flash("Your password has been updated successfully. You can now log in.", "success")
            return redirect(url_for('auth.login'))
            
    except Exception as e:
        flash(f"Error resetting password: {str(e)}", "danger")
        return redirect(url_for('auth.login'))
        
    return render_template('reset_password.html', token=token)

@auth_bp.route('/reset-password-token', methods=['POST'])
def reset_password_token():
    """Handles password reset using a manually entered token code."""
    token = sanitize_input(request.form.get('token'))
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not token or not new_password or not confirm_password:
        flash("All fields are required.", "danger")
        return redirect(url_for('auth.login', active_tab='forgot'))
        
    if new_password != confirm_password:
        flash("Passwords do not match.", "danger")
        return redirect(url_for('auth.login', active_tab='forgot'))
        
    is_strong, message = validate_password_strength(new_password)
    if not is_strong:
        flash(message, "danger")
        return redirect(url_for('auth.login', active_tab='forgot'))
        
    try:
        from datetime import datetime
        # Validate token against password_reset_tokens table
        records = execute_query("SELECT * FROM password_reset_tokens WHERE token = %s", (token,))
        if not records:
            flash("Invalid or expired reset token.", "danger")
            return redirect(url_for('auth.login', active_tab='forgot'))
            
        token_record = records[0]
        # Check if expired
        if datetime.now() > token_record['expires_at']:
            execute_query("DELETE FROM password_reset_tokens WHERE token_id = %s", (token_record['token_id'],), commit=True)
            flash("The reset token has expired. Please request a new one.", "danger")
            return redirect(url_for('auth.login', active_tab='forgot'))
            
        user_id = token_record['user_id']
        hashed = hash_password(new_password)
        
        # Update user password and password_hash
        execute_query("UPDATE users SET password = %s, password_hash = %s WHERE id = %s", (hashed, hashed, user_id), commit=True)
        
        # Delete token
        execute_query("DELETE FROM password_reset_tokens WHERE token_id = %s", (token_record['token_id'],), commit=True)
        
        flash("Your password has been reset successfully. You can now log in.", "success")
        return redirect(url_for('auth.login'))
        
    except Exception as e:
        flash(f"Error resetting password: {str(e)}", "danger")
        return redirect(url_for('auth.login', active_tab='forgot'))
