from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app, origins=os.getenv('CORS_ORIGINS', '*').split(','))

# Import routes
from app.api.routes.project_routes import project_bp
from app.api.routes.chat_routes import chat_bp

# Register blueprints
app.register_blueprint(project_bp, url_prefix='/api/ai')
app.register_blueprint(chat_bp, url_prefix='/api/ai')

@app.route('/')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "PM AI Assistant",
        "version": "1.0.0"
    })

@app.route('/api/health')
def api_health():
    """API health check with details"""
    return jsonify({
        "status": "operational",
        "service": "PM AI Assistant",
        "endpoints": {
            "project_analysis": "/api/ai/analyze-project",
            "generate_activities": "/api/ai/generate-activities/<project_id>",
            "generate_tasks": "/api/ai/generate-tasks/<activity_id>",
            "chat": "/api/ai/chat"
        }
    })

if __name__ == '__main__':
    app.run(
        host=os.getenv('FLASK_HOST', '0.0.0.0'),
        port=int(os.getenv('FLASK_PORT', 5000)),
        debug=os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    )
