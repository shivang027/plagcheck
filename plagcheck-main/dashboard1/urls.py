from django.urls import path
from dashboard1 import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("text/", views.text_detect, name="text_detect"),
    path("image/", views.image_ai_detector, name="image_detect"),
    path("file/", views.file_extract, name="file_detect"),
    path("portfolio/", views.portfolio, name="portfolio"),
     path("vote/submit/", views.submit_vote, name="submit_vote"),
     path("leaderboard/", views.leaderboard, name="leaderboard"),
]