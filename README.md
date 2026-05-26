# Task Management REST API

A small Flask REST API for managing tasks with CRUD operations.

## Architecture
- **Framework**: Flask
- **Database**: SQLite via SQLAlchemy
- **Serialization**: Marshmallow

## Endpoints

| Method | Endpoint         | Description       |
|--------|------------------|-------------------|
| POST   | `/api/tasks`     | Create a task     |
| GET    | `/api/tasks`     | List all tasks    |
| GET    | `/api/tasks/<id>`| Get a single task |
| PUT    | `/api/tasks/<id>`| Update a task     |
| DELETE | `/api/tasks/<id>`| Delete a task     |

### Task Fields
- `title` (string, required)
- `description` (string, optional)
- `due_date` (ISO 8601 datetime, required)
- `status` (string, default 'pending' – one of: pending, in_progress, completed)

## Setup

1. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   venv\Scripts\activate     # Windows
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Run the application:
   ```
   python app.py
   ```

4. The API will be available at `http://localhost:5000`.

## Example Usage

Create a task:
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries", "due_date": "2025-02-01T12:00:00", "status": "pending"}'
```

List all tasks:
```bash
curl http://localhost:5000/api/tasks
```

## Notes
- The database file `tasks.db` will be created in the project root when the app starts.
- For production, consider using a more robust database and setting environment variables.
