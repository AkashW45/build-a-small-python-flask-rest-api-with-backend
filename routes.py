from flask import Blueprint, request, jsonify
from models import db, Task, task_schema, tasks_schema
from datetime import datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/tasks', methods=['POST'])
def create_task():
    """Create a new task"""
    json_data = request.get_json()
    if not json_data:
        return jsonify({'message': 'No input data provided'}), 400
    errors = task_schema.validate(json_data)
    if errors:
        return jsonify(errors), 422

    # Convert due_date string to datetime object
    try:
        due_date = datetime.fromisoformat(json_data['due_date'])
    except (ValueError, KeyError):
        return jsonify({'message': 'Invalid due_date format. Use ISO 8601.'}), 422

    task = Task(
        title=json_data['title'],
        description=json_data.get('description'),
        due_date=due_date,
        status=json_data.get('status', 'pending')
    )
    db.session.add(task)
    db.session.commit()
    result = task_schema.dump(task)
    return jsonify(result), 201

@api_bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks"""
    tasks = Task.query.all()
    result = tasks_schema.dump(tasks)
    return jsonify(result), 200

@api_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Get a single task by ID"""
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'message': 'Task not found'}), 404
    result = task_schema.dump(task)
    return jsonify(result), 200

@api_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Update an existing task"""
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'message': 'Task not found'}), 404
    json_data = request.get_json()
    if not json_data:
        return jsonify({'message': 'No input data provided'}), 400

    # Partial update: only update provided fields
    if 'title' in json_data:
        task.title = json_data['title']
    if 'description' in json_data:
        task.description = json_data['description']
    if 'due_date' in json_data:
        try:
            task.due_date = datetime.fromisoformat(json_data['due_date'])
        except ValueError:
            return jsonify({'message': 'Invalid due_date format. Use ISO 8601.'}), 422
    if 'status' in json_data:
        task.status = json_data['status']

    db.session.commit()
    result = task_schema.dump(task)
    return jsonify(result), 200

@api_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task"""
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'message': 'Task not found'}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Task deleted'}), 200
