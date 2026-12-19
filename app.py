from flask import Flask, redirect, url_for, session, render_template
import logging
from config import Config
from models.db import init_db
from routes.auth import auth_bp
from routes.student import student_bp
from routes.admin import admin_bp

# Silence ChromaDB telemetry logging warnings
logging.getLogger("chromadb.telemetry.product.posthog").setLevel(logging.CRITICAL)

# Set up logging format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_app():
    """Application factory for the College Information and Student Support System."""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize folder structures (uploads/documents, uploads/avatars, vector_db)
    Config.init_folders()
    
    # Initialize MySQL Connection Pool
    db_ok = init_db()
    if not db_ok:
        logger.error("WARNING: MySQL connection pool failed to initialize. Ensure database is running.")
    
    # Register Route Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Global root redirect handler
    @app.route('/')
    def index():
        if 'user_id' in session:
            if session.get('role') == 'admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('student.dashboard'))
        return render_template('index.html')
        
    @app.route('/about')
    def about():
        return render_template('about.html')
        
    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('login.html', active_tab='login'), 404
        
    @app.errorhandler(500)
    def internal_server_error(e):
        logger.error(f"Internal server error: {e}")
        return "<h3>500 Internal Server Error</h3><p>An unexpected database or server error occurred. Please verify MySQL configuration and run status.</p>", 500
        
    return app

app = create_app()

if __name__ == '__main__':
    # Start server locally
    import os
    port = int(os.getenv('PORT', 5001))
    app.run(host='127.0.0.1', port=port, debug=True)
