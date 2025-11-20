from django.urls import path
from dashboard1 import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
]