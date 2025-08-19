from flask import Blueprint, request, jsonify
from app.core.llm_client import gemini_client
import logging
import json

logger = logging.getLogger(__name__)

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/chat/create-project', methods=['POST'])
def create_project_via_chat():
    """Create a project via chat interface"""
    try:
        data = request.get_json()
        
        if not data or 'title' not in data:
            return jsonify({"error": "Project title is required"}), 400
        
        title = data.get('title')
        description = data.get('description', '')
        
        # Use Gemini to generate complete project structure
        project = gemini_client.generate_project_from_title(title)
        
        return jsonify({
            "success": True,
            "project": project
        })
        
    except Exception as e:
        logger.error(f"Error creating project via chat: {e}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route('/chat/create-task', methods=['POST'])
def add_task_via_chat():
    """Add a task via chat interface"""
    try:
        data = request.get_json()
        
        if not data or 'task_title' not in data or 'project_name' not in data:
            return jsonify({"error": "Task title and project name are required"}), 400
        
        task_title = data.get('task_title')
        project_name = data.get('project_name')
        context = data.get('context', '')
        
        # Use Gemini to generate task details
        task = gemini_client.create_task_from_chat(task_title, project_name, context)
        
        return jsonify({
            "success": True,
            "task": task
        })
        
    except Exception as e:
        logger.error(f"Error adding task via chat: {e}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route('/chat/modify-project', methods=['POST'])
def modify_project_via_chat():
    """Modify project via chat interface"""
    try:
        data = request.get_json()
        
        if not data or 'project_name' not in data or 'modification' not in data:
            return jsonify({"error": "Project name and modification details are required"}), 400
        
        project_name = data.get('project_name')
        modification = data.get('modification')
        
        # Use Gemini to handle modification
        prompt = f"""
        Modify the project "{project_name}" based on the following modification: {modification}
        
        Return JSON with updated project structure including any new activities or tasks.
        """
        
        response = gemini_client.model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Clean JSON response
        if result_text.startswith('```json'):
            result_text = result_text[7:]
        if result_text.endswith('```'):
            result_text = result_text[:-3]
        
        result = json.loads(result_text)
        
        return jsonify({
            "success": True,
            "modification": result
        })
        
    except Exception as e:
        logger.error(f"Error modifying project via chat: {e}")
        return jsonify({"error": str(e)}), 500

@chat_bp.route('/chat/message', methods=['POST'])
def send_chat_message():
    """Send a chat message and get AI freeform response"""
    try:
        data = request.get_json()

        if not data or 'message' not in data:
            return jsonify({"error": "Message content is required"}), 400

        message = data.get('message')
        context = data.get('context', {})
        conversation_id = data.get('conversation_id', None)

        # Prompt plus libre
        prompt = f"""
        Utilisateur : {message}

        Contexte : {json.dumps(context, indent=2)}

        Réponds de manière naturelle et utile, en tenant compte du contexte.
        Tu peux t'exprimer librement, sans format JSON, comme dans une conversation.
        """

        # Génération avec Gemini
        response = gemini_client.model.generate_content(prompt)
        response_text = response.text.strip() if hasattr(response, 'text') else ''

        return jsonify({
            "success": True,
            "response": response_text,
            "conversation_id": conversation_id
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

