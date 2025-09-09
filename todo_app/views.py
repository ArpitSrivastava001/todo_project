import json
import logging
import os
import sqlite3

from django.conf import settings
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

logger = logging.getLogger("todo_app")


def get_db_connection():
    """Get database connection using raw sqlite3"""
    db_path = os.path.join(settings.BASE_DIR, "todo.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize the database and create tasks table"""
    try:
        conn = get_db_connection()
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
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization error: {str(e)}")
        raise


init_database()


def task_list_view(request):
    """Render task list template"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
        tasks = [dict(row) for row in cursor.fetchall()]
        conn.close()

        logger.info(f"Retrieved {len(tasks)} tasks for list view")
        return render(request, "todo_app/task_list.html", {"tasks": tasks})
    except Exception as e:
        logger.error(f"Error in task_list_view: {str(e)}")
        return render(
            request,
            "todo_app/task_list.html",
            {"tasks": [], "error": "Failed to load tasks"},
        )


def add_task_view(request):
    """Render task list template"""
    if request.method == "POST":
        try:
            title = request.POST.get("title")
            description = request.POST.get("description", "")
            due_date = request.POST.get("due_date", "")
            status = request.POST.get("status", "pending")

            if not title:
                return render(
                    request, "todo_app/add_task.htmk", {"error": "Title is required"}
                )

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tasks (title, description, due_date, status) VALUES (?, ?, ?, ?)",
                (title, description, due_date, status),
            )
            conn.commit()
            conn.close()

            logger.info(f"New task created: {title}")
            return HttpResponseRedirect(reverse("task_list"))
        except Exception as e:
            logger.error(f"Error creating task: {str(e)}")
            return render(
                request, "todo_app/add_task.html", {"error": "Failed to create task"}
            )
    return render(request, "todo_app/add_task.html")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_tasks(request):
    """API endpoint for tasks list and creation"""
    try:
        if request.method == "GET":
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
            tasks = [dict(row) for row in cursor.fetchall()]
            conn.close()

            logger.info(f"API: Retrieved {len(tasks)} tasks")
            return JsonResponse({"tasks": tasks, "status": "success"})

        if request.method == "POST":
            data = json.loads(request.body)
            title = data.get("title")
            description = data.get("description", "")
            due_date = data.get("due_date", "")
            status = data.get("status", "pending")

            if not title:
                return JsonResponse(
                    {"error": "Title is required", "status": "error"}, status=400
                )

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tasks (title, description, due_date, status) VALUES (?, ?, ?, ?)",
                (title, description, due_date, status),
            )
            task_id = cursor.lastrowid
            conn.commit()
            conn.close()

            logger.info(f"API: New task created with ID {task_id}")
            return JsonResponse(
                {
                    "id": task_id,
                    "title": title,
                    "description": description,
                    "due_date": due_date,
                    "status": status,
                    "message": "Task created successfully",
                },
                status=201,
            )

    except json.JSONDecodeError:
        logger.error("API: Invalid JSON in request body")
        return JsonResponse({"error": "Invalid JSON", "status": "error"}, status=400)
    except Exception as e:
        logger.error(f"API tasks error: {str(e)}")
        return JsonResponse(
            {"error": "Internal server error", "status": "error"}, status=500
        )


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def api_task_detail(request, task_id):
    """API endpoint for individual task operations"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if request.method == "GET":
            # Get specific task
            cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            task = cursor.fetchone()
            conn.close()

            if task:
                logger.info(f"API: Retrieved task {task_id}")
                return JsonResponse(dict(task))
            else:
                return JsonResponse(
                    {"error": "Task not found", "status": "error"}, status=404
                )

        elif request.method == "PUT":
            # Update task
            data = json.loads(request.body)
            title = data.get("title")
            description = data.get("description", "")
            due_date = data.get("due_date", "")
            status = data.get("status", "pending")

            if not title:
                return JsonResponse(
                    {"error": "Title is required", "status": "error"}, status=400
                )

            cursor.execute(
                "UPDATE tasks SET title = ?, description = ?, due_date = ?, status = ? WHERE id = ?",
                (title, description, due_date, status, task_id),
            )

            if cursor.rowcount == 0:
                conn.close()
                return JsonResponse(
                    {"error": "Task not found", "status": "error"}, status=404
                )

            conn.commit()
            conn.close()

            logger.info(f"API: Updated task {task_id}")
            return JsonResponse(
                {
                    "id": task_id,
                    "title": title,
                    "description": description,
                    "due_date": due_date,
                    "status": status,
                    "message": "Task updated successfully",
                }
            )

        elif request.method == "DELETE":
            # Delete task
            cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

            if cursor.rowcount == 0:
                conn.close()
                return JsonResponse(
                    {"error": "Task not found", "status": "error"}, status=404
                )

            conn.commit()
            conn.close()

            logger.info(f"API: Deleted task {task_id}")
            return JsonResponse(
                {"message": "Task deleted successfully", "status": "success"}
            )

    except json.JSONDecodeError:
        logger.error("API: Invalid JSON in request body")
        return JsonResponse({"error": "Invalid JSON", "status": "error"}, status=400)
    except Exception as e:
        logger.error(f"API task detail error: {str(e)}")
        return JsonResponse(
            {"error": "Internal server error", "status": "error"}, status=500
        )
