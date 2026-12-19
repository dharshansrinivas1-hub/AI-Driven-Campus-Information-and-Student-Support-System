import os
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import re
from datetime import datetime
from config import Config

def hash_password(password):
    """Generates a secure hash for a password using scrypt."""
    return generate_password_hash(password)

def verify_password(hashed_password, password):
    """Verifies a password against its hash."""
    if not hashed_password or not password:
        return False
    return check_password_hash(hashed_password, password)

def is_allowed_file(filename):
    """Checks if a document file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def is_allowed_image(filename):
    """Checks if an image file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_IMAGE_EXTENSIONS

def validate_password_strength(password):
    """
    Validates password strength.
    Requires: Min 8 chars, 1 uppercase, 1 lowercase, 1 digit, 1 special character.
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character."
    return True, "Password is strong."

def validate_email(email):
    """Validates email format using regular expressions."""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def sanitize_input(text):
    """Basic helper to sanitize user input and prevent raw XSS tags."""
    if not text:
        return ""
    # Strip HTML tags
    clean = re.compile('<.*?>')
    return re.sub(clean, '', text).strip()

def save_document(file):
    """Saves an uploaded document safely and returns its path and filename."""
    if not file or not is_allowed_file(file.filename):
        return None, "Invalid file format."
        
    filename = secure_filename(file.filename)
    # Append timestamp to make filename unique and prevent overwrite
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    name, ext = os.path.splitext(filename)
    unique_filename = f"{name}_{timestamp}{ext}"
    
    file_path = os.path.join(Config.DOCS_UPLOAD_FOLDER, unique_filename)
    file.save(file_path)
    
    # Return relative path for web referencing and unique filename
    relative_path = os.path.join('uploads', 'documents', unique_filename)
    return relative_path, unique_filename

def save_profile_pic(file):
    """Saves an uploaded profile picture safely and returns its relative path."""
    if not file or not is_allowed_image(file.filename):
        return None, "Invalid image format."
        
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    name, ext = os.path.splitext(filename)
    unique_filename = f"avatar_{timestamp}{ext}"
    
    file_path = os.path.join(Config.AVATARS_UPLOAD_FOLDER, unique_filename)
    file.save(file_path)
    
    # Return relative path for database and rendering
    relative_path = unique_filename
    return relative_path, None
