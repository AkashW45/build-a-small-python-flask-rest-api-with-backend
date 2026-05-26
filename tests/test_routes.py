import pytest
import json
from datetime import datetime
from unittest.mock import MagicMock, patch
from flask import Flask
from routes import api_bp

@pytest.fixture
def app():
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.register_blueprint(api_bp)
    return app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def mock_db_session():
    with patch('models.db.session') as mock_session:
        yield mock_session

@pytest.fixture
def mock_task_model():
    with patch('models.Task') as mock_model:
        yield mock_model

@pytest.fixture
def mock_task_schema():
    with patch('routes.task_schema') as mock_schema:
        mock_schema.validate.return_value = {}
        mock_schema.dump.return_value = {'id': 1, 'title': 'Test', 'description': 'Desc', 'due_date': '2025-02-20T10:00:00', 'status': 'pending'}
        yield mock_schema

@pytest.fixture
def mock_tasks_schema():
    with patch('routes.tasks_schema') as mock_schema:
        mock_schema.dump.return_value = [{'id': 1, 'title': 'Test'}]
        yield mock_schema

def test_create_task_happy_path(client, mock_db_session, mock_task_model, mock_task_schema):
    """Test POST /api/tasks with valid data returns 201."""
    payload = {
        'title': 'Test Task',
        'description': 'A test task',
        'due_date': '2025-02-20T10:00:00',
        'status': 'in_progress'
    }
    mock_task_model_instance = MagicMock()
    mock_task_model.return_value = mock_task_model_instance

    response = client.post('/api/tasks',
                           data=json.dumps(payload),
                           content_type='application/json')
    assert response.status_code == 201
    assert response.json['title'] == 'Test'
    mock_task_schema.validate.assert_called_once_with(payload)
    mock_db_session.add.assert_called_once()
    mock_db_session.commit.assert_called_once()
    mock_task_schema.dump.assert_called_once()

def test_create_task_no_json(client):
    """Test POST /api/tasks with no JSON returns 400."""
    response = client.post('/api/tasks')
    assert response.status_code == 400
    assert response.json['message'] == 'No input data provided'

def test_create_task_invalid_due_date(client, mock_task_schema):
    """Test POST /api/tasks with invalid due_date returns 422."""
    payload = {
        'title': 'Bad Date',
        'due_date': 'not-a-date'
    }
    mock_task_schema.validate.return_value = {}
    response = client.post('/api/tasks',
                           data=json.dumps(payload),
                           content_type='application/json')
    assert response.status_code == 422
    assert 'Invalid due_date' in response.json['message']

def test_get_tasks_happy_path(client, mock_task_model, mock_tasks_schema):
    """Test GET /api/tasks returns list of tasks and 200."""
    mock_task_model.query.all.return_value = [MagicMock(), MagicMock()]
    response = client.get('/api/tasks')
    assert response.status_code == 200
    assert isinstance(response.json, list)
    assert len(response.json) == 1  # because dump returns list of 1 in fixture
    mock_tasks_schema.dump.assert_called_once()

def test_get_tasks_empty_list(client, mock_task_model, mock_tasks_schema):
    """Test GET /api/tasks when no tasks returns empty list."""
    mock_task_model.query.all.return_value = []
    mock_tasks_schema.dump.return_value = []
    response = client.get('/api/tasks')
    assert response.status_code == 200
    assert response.json == []

def test_get_task_happy_path(client, mock_task_model, mock_task_schema):
    """Test GET /api/tasks/<id> returns a task and 200."""
    mock_task = MagicMock()
    mock_task_model.query.get.return_value = mock_task
    response = client.get('/api/tasks/1')
    assert response.status_code == 200
    assert response.json['id'] == 1
    mock_task_model.query.get.assert_called_with(1)
    mock_task_schema.dump.assert_called_once_with(mock_task)

def test_get_task_not_found(client, mock_task_model):
    """Test GET /api/tasks/<id> returns 404 when task missing."""
    mock_task_model.query.get.return_value = None
    response = client.get('/api/tasks/999')
    assert response.status_code == 404
    assert response.json['message'] == 'Task not found'

def test_update_task_happy_path(client, mock_db_session, mock_task_model, mock_task_schema):
    """Test PUT /api/tasks/<id> with valid data updates task and returns 200."""
    mock_task = MagicMock()
    mock_task_model.query.get.return_value = mock_task
    payload = {
        'title': 'Updated Title',
        'status': 'completed'
    }
    response = client.put('/api/tasks/1',
                          data=json.dumps(payload),
                          content_type='application/json')
    assert response.status_code == 200
    assert mock_task.title == 'Updated Title'
    assert mock_task.status == 'completed'
    mock_db_session.commit.assert_called_once()
    mock_task_schema.dump.assert_called_once_with(mock_task)

def test_update_task_not_found(client, mock_task_model):
    """Test PUT /api/tasks/<id> with non-existent task returns 404."""
    mock_task_model.query.get.return_value = None
    response = client.put('/api/tasks/999',
                          data=json.dumps({'title': 'None'}),
                          content_type='application/json')
    assert response.status_code == 404
    assert response.json['message'] == 'Task not found'

def test_update_task_invalid_due_date(client, mock_task_model, mock_task_schema):
    """Test PUT /api/tasks/<id> with invalid due_date returns 422."""
    mock_task = MagicMock()
    mock_task_model.query.get.return_value = mock_task
    payload = {
        'due_date': 'bad-date'
    }
    response = client.put('/api/tasks/1',
                          data=json.dumps(payload),
                          content_type='application/json')
    assert response.status_code == 422
    assert 'Invalid due_date' in response.json['message']

def test_delete_task_happy_path(client, mock_db_session, mock_task_model):
    """Test DELETE /api/tasks/<id> deletes task and returns 200."""
    mock_task = MagicMock()
    mock_task_model.query.get.return_value = mock_task
    response = client.delete('/api/tasks/1')
    assert response.status_code == 200
    assert response.json['message'] == 'Task deleted'
    mock_db_session.delete.assert_called_once_with(mock_task)
    mock_db_session.commit.assert_called_once()

def test_delete_task_not_found(client, mock_task_model):
    """Test DELETE /api/tasks/<id> returns 404 for missing task."""
    mock_task_model.query.get.return_value = None
    response = client.delete('/api/tasks/999')
    assert response.status_code == 404
    assert response.json['message'] == 'Task not found'

# Edge Cases
def test_create_task_without_optional_fields(client, mock_db_session, mock_task_model, mock_task_schema):
    """Test POST /api/tasks with only required fields."""
    payload = {
        'title': 'Minimal Task',
        'due_date': '2025-02-20T10:00:00'
    }
    mock_task_model_instance = MagicMock()
    mock_task_model.return_value = mock_task_model_instance
    response = client.post('/api/tasks',
                           data=json.dumps(payload),
                           content_type='application/json')
    assert response.status_code == 201

def test_update_task_no_json(client, mock_task_model):
    """Test PUT /api/tasks/<id> with no JSON data returns 400."""
    mock_task = MagicMock()
    mock_task_model.query.get.return_value = mock_task
    response = client.put('/api/tasks/1')
    assert response.status_code == 400
    assert response.json['message'] == 'No input data provided'