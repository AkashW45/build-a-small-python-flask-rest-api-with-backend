from flask_sqlalchemy import SQLAlchemy
from marshmallow import fields, validate
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema

db = SQLAlchemy()

class Task(db.Model):
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    due_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')

    def __repr__(self):
        return f'<Task {self.title}>'

class TaskSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Task
        load_instance = True
        include_fk = True

    title = fields.String(required=True, validate=validate.Length(min=1))
    status = fields.String(validate=validate.OneOf(['pending', 'in_progress', 'completed']))

task_schema = TaskSchema()
tasks_schema = TaskSchema(many=True)
