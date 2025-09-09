import json
import os
import sqlite3

from django.conf import settings
from django.test import Client, TestCase


class TodoAPITestCase(TestCase):
    """Test cases for Todo API endpoints"""

    def setUp(self):
        self.client = Client()
        self.db_path = os.path.join(settings.BASE_DIR, "todo.db")

        # Initialize test database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                status TEXT DEFAULT 'pending'
            )
        """
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        # Clean up test data
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks")
        conn.commit()
        conn.close()

    def test_api_get_empty_tasks(self):
        """Test GET /api/tasks/ with no tasks"""
        response = self.client.get("/api/tasks/")
        self.assertEqual(response.status_code, 200)

        data = json.loads(response.content)
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["tasks"], [])

    def test_api_create_task(self):
        """Test POST /api/tasks/ to create a task"""
        task_data = {
            "title": "Test Task",
            "description": "Test Description",
            "due_date": "2023-12-31",
            "status": "pending",
        }

        response = self.client.post(
            "/api/tasks/", data=json.dumps(task_data), content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)

        data = json.loads(response.content)
        self.assertEqual(data["title"], "Test Task")
        self.assertEqual(data["description"], "Test Description")
        self.assertIn("id", data)

    def test_api_create_task_missing_title(self):
        """Test POST /api/tasks/ without required title"""
        task_data = {"description": "Test Description"}

        response = self.client.post(
            "/api/tasks/", data=json.dumps(task_data), content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

        data = json.loads(response.content)
        self.assertEqual(data["status"], "error")
        self.assertIn("Title is required", data["error"])

    def test_api_get_specific_task(self):
        """Test GET /api/tasks/<id>/"""
        # First create a task
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description, due_date, status) VALUES (?, ?, ?, ?)",
            ("Test Task", "Test Description", "2023-12-31", "pending"),
        )
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()

        # Then retrieve it
        response = self.client.get(f"/api/tasks/{task_id}/")
        self.assertEqual(response.status_code, 200)

        data = json.loads(response.content)
        self.assertEqual(data["title"], "Test Task")
        self.assertEqual(data["id"], task_id)

    def test_api_get_nonexistent_task(self):
        """Test GET /api/tasks/<id>/ with non-existent ID"""
        response = self.client.get("/api/tasks/999/")
        self.assertEqual(response.status_code, 404)

        data = json.loads(response.content)
        self.assertEqual(data["status"], "error")
        self.assertIn("Task not found", data["error"])

    def test_api_update_task(self):
        """Test PUT /api/tasks/<id>/"""
        # First create a task
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description, due_date, status) VALUES (?, ?, ?, ?)",
            ("Original Task", "Original Description", "2023-12-31", "pending"),
        )
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()

        # Update the task
        update_data = {
            "title": "Updated Task",
            "description": "Updated Description",
            "due_date": "2024-01-15",
            "status": "completed",
        }

        response = self.client.put(
            f"/api/tasks/{task_id}/",
            data=json.dumps(update_data),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)

        data = json.loads(response.content)
        self.assertEqual(data["title"], "Updated Task")
        self.assertEqual(data["status"], "completed")

    def test_api_delete_task(self):
        """Test DELETE /api/tasks/<id>/"""
        # First create a task
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description, due_date, status) VALUES (?, ?, ?, ?)",
            ("Task to Delete", "Description", "2023-12-31", "pending"),
        )
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()

        # Delete the task
        response = self.client.delete(f"/api/tasks/{task_id}/")
        self.assertEqual(response.status_code, 200)

        data = json.loads(response.content)
        self.assertEqual(data["status"], "success")
        self.assertIn("deleted successfully", data["message"])

        # Verify task is deleted
        response = self.client.get(f"/api/tasks/{task_id}/")
        self.assertEqual(response.status_code, 404)


class TodoTemplateTestCase(TestCase):
    """Test cases for template views"""

    def setUp(self):
        self.client = Client()
        self.db_path = os.path.join(settings.BASE_DIR, "todo.db")

        # Initialize test database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                status TEXT DEFAULT 'pending'
            )
        """
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        # Clean up test data
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks")
        conn.commit()
        conn.close()

    def test_task_list_view(self):
        """Test task list template view"""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My To-Do List")
        self.assertContains(response, "Add New Task")

    def test_add_task_view_get(self):
        """Test add task template view (GET)"""
        response = self.client.get("/add/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Add New Task")
        self.assertContains(response, "Task Title")

    def test_add_task_view_post(self):
        """Test add task template view (POST)"""
        task_data = {
            "title": "Test Template Task",
            "description": "Test Description",
            "due_date": "2023-12-31",
            "status": "pending",
        }

        response = self.client.post("/add/", data=task_data)
        self.assertEqual(response.status_code, 302)  # Redirect to task list

        # Verify task was created
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE title = ?", ("Test Template Task",))
        task = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(task)

    def test_add_task_view_post_missing_title(self):
        """Test add task template view (POST) without title"""
        task_data = {"description": "Test Description"}

        response = self.client.post("/add/", data=task_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Title is required")


# Additional test functions for pytest compatibility
def test_database_connection():
    """Test database connection functionality"""
    from todo_app.views import get_db_connection, init_database

    # Test initialization
    init_database()

    # Test connection
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'")
    result = cursor.fetchone()
    conn.close()

    assert result is not None
    assert result[0] == "tasks"


def test_invalid_json_handling():
    """Test API handling of invalid JSON"""
    from django.test import Client

    client = Client()
    response = client.post(
        "/api/tasks/", data="invalid json", content_type="application/json"
    )

    assert response.status_code == 400

    data = json.loads(response.content)
    assert data["status"] == "error"
    assert "Invalid JSON" in data["error"]
