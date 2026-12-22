from django.urls import path
from . import views
urlpatterns = [
    path("", views.home, name="home"),
    path("accounts/signup/", views.signup, name="signup"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("analyze/", views.analyze, name="analyze"),
    path("history/", views.history, name="history"),
    path("analysis/<int:pk>/", views.result, name="result"),
    path("analysis/<int:pk>/report/", views.report, name="report"),
    path("analysis/<int:pk>/delete/", views.delete, name="delete"),
]
