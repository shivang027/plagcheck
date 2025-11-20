from django.shortcuts import render, redirect
from django.contrib import messages


def dashboard(request):
    if "firebase_user" not in request.session:
        return redirect("login")

    theme = request.session.get("theme", "light-theme")
    return render(request, "dashboard1/dashboard.html", {"theme": theme})
