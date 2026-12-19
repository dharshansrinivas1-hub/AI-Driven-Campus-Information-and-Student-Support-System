from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
from models.db import execute_query
from utils.helpers import sanitize_input, save_profile_pic, hash_password, validate_password_strength, verify_password
from services.rag import search_knowledge_base
from services.llm import generate_llm_response
from config import Config

student_bp = Blueprint('student', __name__)

def login_required(f):
    """Decorator to restrict access to logged-in students."""
    # We allow students only. Admins should go to the admin blueprints.
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'student':
            flash("Please log in as a student to access this page.", "warning")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@student_bp.route('/dashboard')
@login_required
def dashboard():
    """Renders the student dashboard with notices, events, and metrics."""
    user_id = session['user_id']
    try:
        # Fetch current student details
        student_info = execute_query("SELECT * FROM users WHERE id = %s", (user_id,))
        if not student_info:
            session.clear()
            return redirect(url_for('auth.login'))
            
        student = student_info[0]
        # Update session pic just in case
        session['profile_pic'] = student['profile_pic'] or 'default_avatar.png'

        # Fetch recent notices (limit to 5)
        notices = execute_query("SELECT * FROM notices ORDER BY created_at DESC LIMIT 5")
        
        # Fetch upcoming events from academic calendar
        events = execute_query(
            "SELECT * FROM academic_calendar WHERE event_date >= CURDATE() ORDER BY event_date ASC LIMIT 5"
        )
        
        # Fetch placement drives (upcoming and completed stats)
        placements = execute_query(
            "SELECT * FROM placements ORDER BY drive_date DESC LIMIT 5"
        )
        
        return render_template(
            'dashboard.html', 
            student=student, 
            notices=notices, 
            events=events, 
            placements=placements
        )
    except Exception as e:
        flash(f"Error loading dashboard content: {str(e)}", "danger")
        return render_template('dashboard.html', student={}, notices=[], events=[], placements=[])

@student_bp.route('/courses')
@login_required
def courses():
    """Lists all available courses in the institution."""
    try:
        all_courses = execute_query("SELECT * FROM courses ORDER BY name")
        return render_template('courses.html', courses=all_courses)
    except Exception as e:
        flash(f"Failed to retrieve courses: {str(e)}", "danger")
        return render_template('courses.html', courses=[])

@student_bp.route('/placements')
@login_required
def placements():
    """Lists placement drives and statistics."""
    try:
        # Get statistics
        stats = execute_query(
            "SELECT academic_year, COUNT(id) as total_drives, SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) as completed_drives, AVG(package_lpa) as avg_package, MAX(package_lpa) as max_package FROM placements GROUP BY academic_year"
        )
        
        # Get active placement drives
        drives = execute_query("SELECT * FROM placements ORDER BY drive_date DESC")
        
        return render_template('placements.html', drives=drives, stats=stats)
    except Exception as e:
        flash(f"Failed to load placement information: {str(e)}", "danger")
        return render_template('placements.html', drives=[], stats=[])

@student_bp.route('/chat', methods=['GET'])
@login_required
def chat_interface():
    """Loads the AI chatbot interface with user chat history."""
    user_id = session['user_id']
    try:
        # Load conversation history for the student
        history = execute_query(
            "SELECT * FROM chat_history WHERE user_id = %s ORDER BY created_at ASC", 
            (user_id,)
        )
        return render_template('chat.html', history=history)
    except Exception as e:
        flash(f"Error loading chat history: {str(e)}", "danger")
        return render_template('chat.html', history=[])

@student_bp.route('/chat/ask', methods=['POST'])
@login_required
def chat_ask():
    """
    Main endpoint for asking questions to the AI Chatbot.
    Implements: FAQ matching -> Knowledge Base RAG retrieval -> Gemini / Fallback response.
    """
    user_id = session['user_id']
    data = request.get_json() or {}
    question = sanitize_input(data.get('question', ''))
    
    if not question:
        return jsonify({"error": "Empty question provided."}), 400
        
    try:
        # Step 1: Direct FAQ Lookup (Exact or basic substring search)
        faq_match = None
        faq_results = execute_query(
            "SELECT * FROM faq WHERE question LIKE %s",
            (f"%{question}%",)
        )
        if faq_results:
            faq_match = faq_results[0]
            
        # Step 2: Semantic Document Retrieval using the RAG Service
        context_chunks = search_knowledge_base(question, top_k=3)
        
        # Step 3: Response Generation (Gemini or Fallback local retrieval)
        response_text = generate_llm_response(question, context_chunks, faq_match)
        
        # Step 4: Save transaction to MySQL Chat History
        execute_query(
            "INSERT INTO chat_history (user_id, question, response) VALUES (%s, %s, %s)",
            (user_id, question, response_text),
            commit=True
        )
        
        return jsonify({
            "question": question,
            "response": response_text
        })
    except Exception as e:
        current_app.logger.error(f"Error in chat_ask: {e}")
        return jsonify({
            "error": "Failed to generate response.",
            "details": str(e)
        }), 500

@student_bp.route('/chat/clear', methods=['POST'])
@login_required
def chat_clear():
    """Clears the chat history of the logged-in student."""
    user_id = session['user_id']
    try:
        execute_query("DELETE FROM chat_history WHERE user_id = %s", (user_id,), commit=True)
        return jsonify({"success": "Chat history cleared successfully."})
    except Exception as e:
        return jsonify({"error": f"Failed to clear history: {str(e)}"}), 500

@student_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Handles viewing and updating student profile."""
    user_id = session['user_id']
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_profile':
            name = sanitize_input(request.form.get('name'))
            roll_number = sanitize_input(request.form.get('roll_number'))
            department = sanitize_input(request.form.get('department'))
            
            if not name:
                flash("Name is required.", "danger")
                return redirect(url_for('student.profile'))
                
            try:
                execute_query(
                    "UPDATE users SET name = %s, roll_number = %s, department = %s WHERE id = %s",
                    (name, roll_number, department, user_id),
                    commit=True
                )
                session['name'] = name
                session['user_name'] = name
                flash("Profile details updated successfully.", "success")
            except Exception as e:
                flash(f"Failed to update profile: {str(e)}", "danger")
                
        elif action == 'upload_avatar':
            if 'profile_pic' not in request.files:
                flash("No file uploaded.", "danger")
                return redirect(url_for('student.profile'))
                
            file = request.files['profile_pic']
            if file.filename == '':
                flash("No file selected.", "danger")
                return redirect(url_for('student.profile'))
                
            avatar_path, error = save_profile_pic(file)
            if error:
                flash(error, "danger")
                return redirect(url_for('student.profile'))
                
            try:
                execute_query(
                    "UPDATE users SET profile_pic = %s WHERE id = %s",
                    (avatar_path, user_id),
                    commit=True
                )
                session['profile_pic'] = avatar_path
                flash("Profile picture uploaded successfully.", "success")
            except Exception as e:
                flash(f"Database update failed: {str(e)}", "danger")
                
        elif action == 'change_password':
            old_password = request.form.get('old_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            if not old_password or not new_password or not confirm_password:
                flash("All password fields are required.", "danger")
                return redirect(url_for('student.profile'))
                
            try:
                # Fetch password hash
                user = execute_query("SELECT password FROM users WHERE id = %s", (user_id,))
                if not verify_password(user[0]['password'], old_password):
                    flash("Incorrect current password.", "danger")
                    return redirect(url_for('student.profile'))
                    
                if new_password != confirm_password:
                    flash("New passwords do not match.", "danger")
                    return redirect(url_for('student.profile'))
                    
                is_strong, message = validate_password_strength(new_password)
                if not is_strong:
                    flash(message, "danger")
                    return redirect(url_for('student.profile'))
                    
                hashed = hash_password(new_password)
                execute_query("UPDATE users SET password = %s WHERE id = %s", (hashed, user_id), commit=True)
                flash("Password updated successfully.", "success")
            except Exception as e:
                flash(f"Failed to change password: {str(e)}", "danger")
                
        return redirect(url_for('student.profile'))
        
    try:
        student = execute_query("SELECT * FROM users WHERE id = %s", (user_id,))[0]
        return render_template('profile.html', student=student)
    except Exception as e:
        flash(f"Error loading profile: {str(e)}", "danger")
        return redirect(url_for('student.dashboard'))
