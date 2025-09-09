from django.urls import path

from . import views

urlpatterns = [
    # Template URLs
    path("", views.task_list_view, name="task_list"),
    path("add/", views.add_task_view, name="add_task"),
    # API URLs
    path("api/tasks/", views.api_tasks, name="api_tasks"),
    path("api/tasks/<int:task_id>/", views.api_task_detail, name="api_task_detail"),
]
