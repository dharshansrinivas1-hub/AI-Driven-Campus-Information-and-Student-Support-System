from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app, jsonify
import os
from models.db import execute_query
from utils.helpers import sanitize_input, save_document
from services.rag import index_document, delete_indexed_document
from config import Config

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    """Decorator to restrict access to logged-in administrators."""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash("Administrator access required.", "danger")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/')
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Renders administrative summary and metrics."""
    try:
        # Fetch stats counts
        students_count = execute_query("SELECT COUNT(*) as cnt FROM users")[0]['cnt']
        docs_count = execute_query("SELECT COUNT(*) as cnt FROM documents")[0]['cnt']
        notices_count = execute_query("SELECT COUNT(*) as cnt FROM notices")[0]['cnt']
        chats_count = execute_query("SELECT COUNT(*) as cnt FROM chat_history")[0]['cnt']
        
        # Recent document logs
        recent_docs = execute_query("SELECT * FROM documents ORDER BY uploaded_at DESC LIMIT 5")
        
        return render_template(
            'admin/dashboard.html', 
            students_count=students_count,
            docs_count=docs_count,
            notices_count=notices_count,
            chats_count=chats_count,
            recent_docs=recent_docs
        )
    except Exception as e:
        flash(f"Error loading admin dashboard: {str(e)}", "danger")
        return render_template('admin/dashboard.html', students_count=0, docs_count=0, notices_count=0, chats_count=0, recent_docs=[])

# --- User Management ---
@admin_bp.route('/users')
@admin_required
def users():
    """Lists registered student accounts."""
    try:
        students = execute_query("SELECT id, name, email, roll_number, department, created_at FROM users ORDER BY name")
        return render_template('admin/users.html', students=students)
    except Exception as e:
        flash(f"Failed to fetch students list: {str(e)}", "danger")
        return render_template('admin/users.html', students=[])

@admin_bp.route('/users/delete/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    """Deletes a student account and cascades chat history."""
    try:
        execute_query("DELETE FROM users WHERE id = %s", (user_id,), commit=True)
        flash("Student account and chat history deleted successfully.", "success")
    except Exception as e:
        flash(f"Failed to delete student: {str(e)}", "danger")
    return redirect(url_for('admin.users'))

# --- Document & RAG Management ---
@admin_bp.route('/documents', methods=['GET', 'POST'])
@admin_required
def documents():
    """Manages document uploads, processing, and vector search indexing."""
    if request.method == 'POST':
        title = sanitize_input(request.form.get('title'))
        category = sanitize_input(request.form.get('category'))
        
        if 'document' not in request.files:
            flash("No file part provided.", "danger")
            return redirect(url_for('admin.documents'))
            
        file = request.files['document']
        if file.filename == '':
            flash("No file selected.", "danger")
            return redirect(url_for('admin.documents'))
            
        if not title or not category:
            flash("Title and category are required.", "danger")
            return redirect(url_for('admin.documents'))
            
        # Save file to uploads folder
        file_path, filename = save_document(file)
        if not file_path or "Invalid" in file_path:
            flash(filename, "danger") # filename holds error details here
            return redirect(url_for('admin.documents'))
            
        file_type = filename.rsplit('.', 1)[1].lower()
        
        try:
            # 1. Insert into MySQL documents table
            doc_id = execute_query(
                "INSERT INTO documents (title, file_path, file_type, category) VALUES (%s, %s, %s, %s)",
                (title, file_path, file_type, category),
                commit=True
            )
            
            # 2. Feed to RAG service to chunk, generate embeddings and index in ChromaDB
            success = index_document(doc_id, title, file_path, file_type, category)
            
            if success:
                # Also log file to uploaded_files for general record keeping
                execute_query(
                    "INSERT INTO uploaded_files (filename, file_path, file_type) VALUES (%s, %s, %s)",
                    (filename, file_path, file_type),
                    commit=True
                )
                flash(f"Document '{title}' uploaded and indexed into AI Knowledge Base successfully.", "success")
            else:
                # Rollback insertion if indexing failed
                execute_query("DELETE FROM documents WHERE id = %s", (doc_id,), commit=True)
                # Remove file from disk
                abs_path = os.path.join(Config.BASE_DIR, 'static', file_path)
                if os.path.exists(abs_path):
                    os.remove(abs_path)
                flash("Document uploaded, but AI indexing failed. File removed.", "danger")
                
        except Exception as e:
            flash(f"Failed to process document upload: {str(e)}", "danger")
            
        return redirect(url_for('admin.documents'))
        
    try:
        docs = execute_query("SELECT * FROM documents ORDER BY uploaded_at DESC")
        return render_template('admin/documents.html', documents=docs)
    except Exception as e:
        flash(f"Failed to fetch documents: {str(e)}", "danger")
        return render_template('admin/documents.html', documents=[])

@admin_bp.route('/documents/delete/<int:doc_id>', methods=['POST'])
@admin_required
def delete_document(doc_id):
    """Deletes a document from the database and removes chunks from the Vector Store."""
    try:
        doc = execute_query("SELECT * FROM documents WHERE id = %s", (doc_id,))
        if not doc:
            flash("Document not found.", "danger")
            return redirect(url_for('admin.documents'))
            
        file_path = doc[0]['file_path']
        
        # 1. Remove from vector store
        delete_indexed_document(doc_id)
        
        # 2. Delete from MySQL
        execute_query("DELETE FROM documents WHERE id = %s", (doc_id,), commit=True)
        
        # 3. Delete file from physical storage
        abs_path = os.path.join(Config.BASE_DIR, 'static', file_path)
        if os.path.exists(abs_path):
            os.remove(abs_path)
            
        flash("Document deleted and index removed successfully.", "success")
    except Exception as e:
        flash(f"Error deleting document: {str(e)}", "danger")
        
    return redirect(url_for('admin.documents'))

# --- Notice Management (CRUD) ---
@admin_bp.route('/notices', methods=['GET', 'POST'])
@admin_required
def notices():
    """Lists notices and handles creating new ones."""
    if request.method == 'POST':
        title = sanitize_input(request.form.get('title'))
        content = sanitize_input(request.form.get('content'))
        category = sanitize_input(request.form.get('category'))
        
        if not title or not content or not category:
            flash("All notice fields are required.", "danger")
            return redirect(url_for('admin.notices'))
            
        try:
            execute_query(
                "INSERT INTO notices (title, content, category) VALUES (%s, %s, %s)",
                (title, content, category),
                commit=True
            )
            flash("Notice published successfully.", "success")
        except Exception as e:
            flash(f"Failed to publish notice: {str(e)}", "danger")
        return redirect(url_for('admin.notices'))
        
    try:
        all_notices = execute_query("SELECT * FROM notices ORDER BY created_at DESC")
        return render_template('admin/notices.html', notices=all_notices)
    except Exception as e:
        flash(f"Failed to load notices: {str(e)}", "danger")
        return render_template('admin/notices.html', notices=[])

@admin_bp.route('/notices/edit/<int:notice_id>', methods=['POST'])
@admin_required
def edit_notice(notice_id):
    """Edits an existing notice board item."""
    title = sanitize_input(request.form.get('title'))
    content = sanitize_input(request.form.get('content'))
    category = sanitize_input(request.form.get('category'))
    
    if not title or not content or not category:
        flash("All notice fields are required.", "danger")
        return redirect(url_for('admin.notices'))
        
    try:
        execute_query(
            "UPDATE notices SET title = %s, content = %s, category = %s WHERE id = %s",
            (title, content, category, notice_id),
            commit=True
        )
        flash("Notice updated successfully.", "success")
    except Exception as e:
        flash(f"Failed to update notice: {str(e)}", "danger")
    return redirect(url_for('admin.notices'))

@admin_bp.route('/notices/delete/<int:notice_id>', methods=['POST'])
@admin_required
def delete_notice(notice_id):
    """Deletes a notice board item."""
    try:
        execute_query("DELETE FROM notices WHERE id = %s", (notice_id,), commit=True)
        flash("Notice deleted successfully.", "success")
    except Exception as e:
        flash(f"Failed to delete notice: {str(e)}", "danger")
    return redirect(url_for('admin.notices'))

# --- Placement Drives Management (CRUD) ---
@admin_bp.route('/placements', methods=['GET', 'POST'])
@admin_required
def placements():
    """Lists companies and handles adding new drives."""
    if request.method == 'POST':
        company_name = sanitize_input(request.form.get('company_name'))
        drive_date = sanitize_input(request.form.get('drive_date'))
        eligibility = sanitize_input(request.form.get('eligibility'))
        package_lpa = request.form.get('package_lpa')
        details = sanitize_input(request.form.get('details'))
        academic_year = sanitize_input(request.form.get('academic_year'))
        status = sanitize_input(request.form.get('status'))
        
        if not company_name or not drive_date or not package_lpa or not academic_year:
            flash("Basic placement details are required.", "danger")
            return redirect(url_for('admin.placements'))
            
        try:
            execute_query(
                "INSERT INTO placements (company_name, drive_date, eligibility, package_lpa, details, academic_year, status) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (company_name, drive_date, eligibility, float(package_lpa), details, academic_year, status),
                commit=True
            )
            flash("Placement drive details saved.", "success")
        except Exception as e:
            flash(f"Failed to save drive details: {str(e)}", "danger")
        return redirect(url_for('admin.placements'))
        
    try:
        drives = execute_query("SELECT * FROM placements ORDER BY drive_date DESC")
        return render_template('admin/placements.html', drives=drives)
    except Exception as e:
        flash(f"Failed to retrieve placement records: {str(e)}", "danger")
        return render_template('admin/placements.html', drives=[])

@admin_bp.route('/placements/edit/<int:drive_id>', methods=['POST'])
@admin_required
def edit_placement(drive_id):
    """Edits an existing placement drive record."""
    company_name = sanitize_input(request.form.get('company_name'))
    drive_date = sanitize_input(request.form.get('drive_date'))
    eligibility = sanitize_input(request.form.get('eligibility'))
    package_lpa = request.form.get('package_lpa')
    details = sanitize_input(request.form.get('details'))
    academic_year = sanitize_input(request.form.get('academic_year'))
    status = sanitize_input(request.form.get('status'))
    
    if not company_name or not drive_date or not package_lpa or not academic_year:
        flash("Basic details are required.", "danger")
        return redirect(url_for('admin.placements'))
        
    try:
        execute_query(
            "UPDATE placements SET company_name = %s, drive_date = %s, eligibility = %s, package_lpa = %s, details = %s, academic_year = %s, status = %s WHERE id = %s",
            (company_name, drive_date, eligibility, float(package_lpa), details, academic_year, status, drive_id),
            commit=True
        )
        flash("Placement record updated successfully.", "success")
    except Exception as e:
        flash(f"Failed to update placement details: {str(e)}", "danger")
    return redirect(url_for('admin.placements'))

@admin_bp.route('/placements/delete/<int:drive_id>', methods=['POST'])
@admin_required
def delete_placement(drive_id):
    """Deletes a placement drive record."""
    try:
        execute_query("DELETE FROM placements WHERE id = %s", (drive_id,), commit=True)
        flash("Placement record deleted.", "success")
    except Exception as e:
        flash(f"Failed to delete record: {str(e)}", "danger")
    return redirect(url_for('admin.placements'))

# --- FAQ Management (CRUD) ---
@admin_bp.route('/faqs', methods=['GET', 'POST'])
@admin_required
def faqs():
    """Lists FAQs and manages additions."""
    if request.method == 'POST':
        question = sanitize_input(request.form.get('question'))
        answer = sanitize_input(request.form.get('answer'))
        category = sanitize_input(request.form.get('category'))
        
        if not question or not answer or not category:
            flash("All FAQ details are required.", "danger")
            return redirect(url_for('admin.faqs'))
            
        try:
            execute_query(
                "INSERT INTO faq (question, answer, category) VALUES (%s, %s, %s)",
                (question, answer, category),
                commit=True
            )
            flash("FAQ added successfully.", "success")
        except Exception as e:
            flash(f"Failed to add FAQ: {str(e)}", "danger")
        return redirect(url_for('admin.faqs'))
        
    try:
        faqs_list = execute_query("SELECT * FROM faq ORDER BY category, id")
        return render_template('admin/faqs.html', faqs=faqs_list)
    except Exception as e:
        flash(f"Failed to load FAQs list: {str(e)}", "danger")
        return render_template('admin/faqs.html', faqs=[])

@admin_bp.route('/faqs/edit/<int:faq_id>', methods=['POST'])
@admin_required
def edit_faq(faq_id):
    """Edits an existing FAQ."""
    question = sanitize_input(request.form.get('question'))
    answer = sanitize_input(request.form.get('answer'))
    category = sanitize_input(request.form.get('category'))
    
    if not question or not answer or not category:
        flash("All details are required.", "danger")
        return redirect(url_for('admin.faqs'))
        
    try:
        execute_query(
            "UPDATE faq SET question = %s, answer = %s, category = %s WHERE id = %s",
            (question, answer, category, faq_id),
            commit=True
        )
        flash("FAQ updated successfully.", "success")
    except Exception as e:
        flash(f"Failed to update FAQ: {str(e)}", "danger")
    return redirect(url_for('admin.faqs'))

@admin_bp.route('/faqs/delete/<int:faq_id>', methods=['POST'])
@admin_required
def delete_faq(faq_id):
    """Deletes an FAQ."""
    try:
        execute_query("DELETE FROM faq WHERE id = %s", (faq_id,), commit=True)
        flash("FAQ deleted successfully.", "success")
    except Exception as e:
        flash(f"Failed to delete FAQ: {str(e)}", "danger")
    return redirect(url_for('admin.faqs'))
