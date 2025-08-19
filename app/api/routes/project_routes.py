from flask import Blueprint, request, jsonify
from app.core.database import db_manager
from app.core.llm_client import gemini_client
import logging

logger = logging.getLogger(__name__)

project_bp = Blueprint('project', __name__)

@project_bp.route('/analyze-project', methods=['POST'])
def analyze_project():
    """Analyze a project and generate activities/tasks"""
    try:
        data = request.get_json()
        
        if not data or 'title' not in data:
            return jsonify({"error": "Project title is required"}), 400
        
        project_title = data.get('title')
        project_description = data.get('description', '')
        
        # Use Gemini to analyze the project
        analysis = gemini_client.analyze_project(project_title, project_description)
        
        return jsonify({
            "success": True,
            "analysis": analysis,
            "project": {
                "title": project_title,
                "description": project_description
            }
        })
        
    except Exception as e:
        logger.error(f"Error analyzing project: {e}")
        return jsonify({"error": str(e)}), 500

@project_bp.route('/generate-activities/<int:project_id>', methods=['POST'])
def generate_activities(project_id):
    """Generate activities for a specific project"""
    try:
        # Get project details
        project = db_manager.get_project_by_id(project_id)
        if not project:
            return jsonify({"error": "Project not found"}), 404
        
        # Generate activities using Gemini
        analysis = gemini_client.analyze_project(
            project['title'], 
            project['description']
        )
        
        # Store activities in database (optional - can be done via Laravel)
        activities = []
        for activity_data in analysis.get('activities', []):
            activity = {
                "title": activity_data['title'],
                "description": activity_data['description'],
                "tasks": activity_data.get('tasks', [])
            }
            activities.append(activity)
        
        return jsonify({
            "success": True,
            "project": {
                "id": project['id'],
                "title": project['title']
            },
            "activities": activities
        })
        
    except Exception as e:
        logger.error(f"Error generating activities: {e}")
        return jsonify({"error": str(e)}), 500

@project_bp.route('/generate-tasks/<int:activity_id>', methods=['POST'])
def generate_tasks(activity_id):
    """Generate tasks for a specific activity"""
    try:
        # Get activity details
        session = db_manager.get_session()
        query = """
            SELECT a.id, a.title, a.description, a.project_id, p.title as project_title
            FROM activities a
            JOIN projects p ON a.project_id = p.id
            WHERE a.id = :activity_id
        """
        result = session.execute(query, {"activity_id": activity_id})
        activity = result.fetchone()
        
        if not activity:
            return jsonify({"error": "Activity not found"}), 404
        
        # Generate tasks using Gemini
        prompt = f"""
        Generate specific tasks for the activity: {activity.title}
        Project: {activity.project_title}
        Activity Description: {activity.description}
        
        Return JSON with tasks including title, description, estimated hours, and priority.
        """
        
        # For now, use the existing analyze method
        analysis = gemini_client.analyze_project(
            f"Activity: {activity.title}",
            activity.description
        )
        
        return jsonify({
            "success": True,
            "activity": {
                "id": activity.id,
                "title": activity.title
            },
            "tasks": analysis.get('activities', [{}])[0].get('tasks', [])
        })
        
    except Exception as e:
        logger.error(f"Error generating tasks: {e}")
        return jsonify({"error": str(e)}), 500

@project_bp.route('/projects', methods=['GET'])
def get_all_projects():
    """Get all projects for AI memory/context"""
    try:
        projects = db_manager.get_all_projects()
        return jsonify({
            "success": True,
            "projects": projects,
            "count": len(projects)
        })
    except Exception as e:
        logger.error(f"Error fetching projects: {e}")
        return jsonify({"error": str(e)}), 500

@project_bp.route('/projects/<int:project_id>/activities', methods=['GET'])
def get_project_activities(project_id):
    """Get activities for a specific project"""
    try:
        activities = db_manager.get_activities_by_project(project_id)
        return jsonify({
            "success": True,
            "project_id": project_id,
            "activities": activities
        })
    except Exception as e:
        logger.error(f"Error fetching activities: {e}")
        return jsonify({"error": str(e)}), 500
