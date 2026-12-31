from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("goals/", views.goals_view, name="goals"),
    path("tasks/", views.tasks_view, name="tasks"),
    path("tasks/<int:task_id>/toggle/", views.toggle_task, name="toggle_task"),
    path("planner/", views.planner_view, name="planner"),
    path("money/", views.money_view, name="money"),
    path("reports/", views.reports_view, name="reports"),
]
