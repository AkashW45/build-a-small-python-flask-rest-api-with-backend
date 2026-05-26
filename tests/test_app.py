import pytest
from app import create_app
from models import db, Task

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        db.create_all()
    yield app
    with app.app_context():
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_get_tasks_empty(client):
    resp = client.get('/tasks')
    assert resp.status_code == 200
    assert resp.json == []

def test_create_task(client):
    task_data = {
        'title': 'Test Task',
        'description': 'Test description',
        'due_date': '2025-01-01',
        'status': 'pending'
    }
    resp = client.post('/tasks', json=task_data)
    assert resp.status_code == 201
    assert resp.json['title'] == 'Test Task'

def test_get_task_not_found(client):
    resp = client.get('/tasks/999')
    assert resp.status_code == 404

def test_update_task(client):
    client.post('/tasks', json={
        'title': 'Old Title',
        'description': 'desc',
        'due_date': '2025-01-01',
        'status': 'pending'
    })
    updated = {
        'title': 'New Title',
        'description': 'desc',
        'due_date': '2025-01-01',
        'status': 'done'
    }
    resp = client.put('/tasks/1', json=updated)
    assert resp.status_code == 200
    assert resp.json['title'] == 'New Title'
    assert resp.json['status'] == 'done'

def test_delete_task(client):
    client.post('/tasks', json={
        'title': 'To delete',
        'description': 'desc',
        'due_date': '2025-01-01',
        'status': 'pending'
    })
    resp = client.delete('/tasks/1')
    assert resp.status_code == 204
    get_resp = client.get('/tasks/1')
    assert get_resp.status_code == 404