import pytest
from datetime import datetime, timedelta
from flask import Flask
from marshmallow import ValidationError
from models import db, Task, TaskSchema, task_schema, tasks_schema

@pytest.fixture
def app():
    """Create and configure a Flask app with an in-memory database."""
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['TESTING'] = True
    db.init_app(app)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

def test_task_creation_and_repr(app):
    """Happy path: create a Task and verify its attributes and repr."""
    with app.app_context():
        task = Task(
            title='Test Task',
            description='A sample task',
            due_date=datetime.utcnow(),
            status='pending'
        )
        db.session.add(task)
        db.session.commit()
        assert task.id is not None
        assert task.title == 'Test Task'
        assert task.description == 'A sample task'
        assert task.status == 'pending'
        assert repr(task) == f'<Task Test Task>'

def test_task_schema_dump_single(app):
    """Happy path: serialize a single Task using task_schema."""
    with app.app_context():
        due = datetime(2025, 12, 31, 12, 0, 0)
        task = Task(
            title='Dump me',
            description='Description',
            due_date=due,
            status='in_progress'
        )
        db.session.add(task)
        db.session.commit()
        result = task_schema.dump(task)
        assert result['title'] == 'Dump me'
        assert result['description'] == 'Description'
        assert result['due_date'] == due.isoformat()
        assert result['status'] == 'in_progress'
        assert 'id' in result

def test_task_schema_load_valid_data(app):
    """Happy path: deserialize valid data into a Task via task_schema.load."""
    with app.app_context():
        valid_data = {
            'title': 'Load Test',
            'description': 'Valid description',
            'due_date': (datetime.utcnow() + timedelta(days=1)).isoformat(),
            'status': 'completed'
        }
        task = task_schema.load(valid_data)
        assert isinstance(task, Task)
        assert task.title == 'Load Test'
        assert task.status == 'completed'

def test_task_schema_load_missing_title(app):
    """Error path: load data without required title -> ValidationError."""
    with app.app_context():
        incomplete = {
            'description': 'Missing title',
            'due_date': datetime.utcnow().isoformat(),
            'status': 'pending'
        }
        with pytest.raises(ValidationError) as exc_info:
            task_schema.load(incomplete)
        assert 'title' in exc_info.value.messages

def test_task_schema_load_invalid_status(app):
    """Error path: load data with an invalid status -> ValidationError."""
    with app.app_context():
        bad_data = {
            'title': 'Bad status',
            'due_date': datetime.utcnow().isoformat(),
            'status': 'archived'
        }
        with pytest.raises(ValidationError) as exc_info:
            task_schema.load(bad_data)
        assert 'status' in exc_info.value.messages

def test_task_schema_load_title_too_short(app):
    """Edge case: title with length 0 violates min=1 validation."""
    with app.app_context():
        short_data = {
            'title': '',
            'due_date': datetime.utcnow().isoformat(),
            'status': 'pending'
        }
        with pytest.raises(ValidationError) as exc_info:
            task_schema.load(short_data)
        assert 'title' in exc_info.value.messages