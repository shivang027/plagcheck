from django.urls import path
from account1 import views

urlpatterns = [
    path("login/", views.login, name="login"),
    path("signup/", views.signup, name="signup"),
    path("logout/", views.logout, name="logout"),
    path("forgot-password/", views.forgot_password, name="forgot_password"),
    path('toggle-theme/', views.toggle_theme, name='toggle_theme'),
    
]
