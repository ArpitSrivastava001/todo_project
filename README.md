# Django To-Do List Project

A simple Django web application for managing tasks with RESTful API endpoints and web templates.

## Features

- **CRUD Operations**: Create, Read, Update, Delete tasks via API
- **Web Interface**: HTML templates for viewing and adding tasks
- **Raw SQL**: Direct database operations without Django ORM
- **API Documentation**: Complete REST API documentation
- **Testing**: Comprehensive test suite with pytest
- **Logging**: Application logging and exception handling
- **Responsive Design**: Mobile-friendly CSS styling

## Project Structure

```
todo_project/
├── manage.py
├── requirements.txt
├── pytest.ini
├── todo_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── todo_app/
│   ├── __init__.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
├── templates/
│   └── todo_app/
│       ├── task_list.html
│       └── add_task.html
└── static/
    └── css/
        └── style.css
```

## Setup Instructions

### 1. Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### 2. Installation

1. **Clone or extract the project:**
```bash
cd todo_project
```

2. **Create virtual environment:**
```bash
python -m venv venv
```

3. **Activate virtual environment:**

On Windows:
```bash
venv\Scripts\activate
```

On macOS/Linux:
```bash
source venv/bin/activate
```

4. **Install dependencies:**
```bash
pip install -r requirements.txt
```

5. **Run database migrations (optional - we use raw SQL):**
```bash
python manage.py migrate
```

### 3. Running the Application

1. **Start the development server:**
```bash
python manage.py runserver
```

2. **Access the application:**
- Web Interface: http://localhost:8000/
- API Endpoints: http://localhost:8000/api/tasks/

## API Endpoints

### Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tasks/` | Get all tasks |
| POST | `/api/tasks/` | Create new task |
| GET | `/api/tasks/{id}/` | Get specific task |
| PUT | `/api/tasks/{id}/` | Update task |
| DELETE | `/api/tasks/{id}/` | Delete task |

### Request/Response Format

**Create Task (POST /api/tasks/):**
```json
{
    "title": "Complete project",
    "description": "Finish the todo app",
    "due_date": "2023-12-31",
    "status": "pending"
}
```

**Response:**
```json
{
    "id": 1,
    "title": "Complete project",
    "description": "Finish the todo app",
    "due_date": "2023-12-31",
    "status": "pending",
    "message": "Task created successfully"
}
```

## Database Schema

**Tasks Table:**
- `id` - INTEGER PRIMARY KEY (auto-increment)
- `title` - TEXT NOT NULL
- `description` - TEXT (optional)
- `due_date` - TEXT (optional, date format)
- `status` - TEXT (default: 'pending')

**Status Values:**
- `pending` - Task not started
- `in_progress` - Task in progress
- `completed` - Task completed

## Web Interface

### Templates
1. **Task List** (`/`) - Display all tasks in a responsive grid
2. **Add Task** (`/add/`) - Form to create new tasks

### Features
- Responsive design for mobile and desktop
- Form validation with error messages
- Status indicators with color coding
- Clean, modern UI with CSS styling

## Testing

### Run Tests

**Using Django test runner:**
```bash
python manage.py test
```

**Using pytest:**
```bash
pytest
```

**Run specific test file:**
```bash
pytest todo_app/tests.py
```

### Test Coverage
- API endpoint functionality
- Template rendering
- Database operations
- Error handling
- Form validation

## Logging

The application logs important events to:
- Console output
- File: `todo_app.log`

Log levels configured for INFO and above.

## Example Usage

### API Examples with curl

**Get all tasks:**
```bash
curl http://localhost:8000/api/tasks/
```

**Create a task:**
```bash
curl -X POST http://localhost:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn Django", "description": "Complete tutorial"}'
```

**Update a task:**
```bash
curl -X PUT http://localhost:8000/api/tasks/1/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn Django", "status": "completed"}'
```

**Delete a task:**
```bash
curl -X DELETE http://localhost:8000/api/tasks/1/
```

## Technical Implementation

### Key Features
- **No Django ORM**: Uses raw SQLite3 connections
- **Function-based Views**: Simple, readable view functions
- **Exception Handling**: Comprehensive error handling with logging
- **CSRF Protection**: Disabled for API endpoints, enabled for forms
- **Input Validation**: Server-side validation for all inputs

### Security Notes
- CSRF protection enabled for web forms
- Input sanitization through parameterized queries
- Basic error handling to prevent information disclosure

## Development Notes

### Code Quality
- Clean, readable code structure
- Comprehensive comments and docstrings
- Consistent naming conventions
- Proper separation of concerns

### Best Practices
- Raw SQL with parameter binding (no SQL injection)
- Proper exception handling
- Logging for debugging and monitoring
- Responsive web design
- RESTful API design principles

## Deployment Considerations

For production deployment:

1. **Environment Variables:**
   - Set `DEBUG = False`
   - Use environment variables for sensitive settings
   - Configure proper `ALLOWED_HOSTS`

2. **Database:**
   - Consider PostgreSQL for production
   - Implement proper database backups

3. **Security:**
   - Use HTTPS
   - Implement proper authentication
   - Configure CORS if needed

4. **Performance:**
   - Enable caching
   - Use proper web server (nginx + gunicorn)
   - Implement database indexing

## License

This project is for educational purposes.

## Support

For questions or issues, please check:
1. API documentation
2. Test cases for usage examples
3. Django documentation for framework-specific questions