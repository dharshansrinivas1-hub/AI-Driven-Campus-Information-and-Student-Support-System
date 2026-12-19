import os
from dotenv import load_dotenv

# Load environmental variables from .env if it exists
load_dotenv()

class Config:
    # Flask configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_college_campus_secret_key_129847192')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = FLASK_ENV == 'development'
    
    # Database configuration
    DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'campus_support_db')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    
    # Upload configuration
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    DOCS_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, 'documents')
    AVATARS_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, 'avatars')
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # AI and Vector DB config
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    VECTOR_DB_DIR = os.path.join(BASE_DIR, 'vector_db')
    
    # Initialize folder structures
    @classmethod
    def init_folders(cls):
        os.makedirs(cls.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(cls.DOCS_UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(cls.AVATARS_UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(cls.VECTOR_DB_DIR, exist_ok=True)
