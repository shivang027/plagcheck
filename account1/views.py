from django.shortcuts import render, redirect
from django.contrib import messages
from plagcheck.firebase_config import auth   # import Firebase auth

# ------------ SIGNUP ------------------
def signup(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user = auth.create_user_with_email_and_password(email, password)
            messages.success(request, "Account created successfully!")
            return redirect("login")
        except Exception as e:
            messages.error(request, "Signup failed: " + str(e))
            return redirect("signup")

    return render(request, "auth/register.html")


# ------------ LOGIN ------------------
def login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user = auth.sign_in_with_email_and_password(email, password)
            request.session["firebase_user"] = user["idToken"]
            return redirect("dashboard")
        except Exception as e:
            messages.error(request, "Invalid email or password")
            return redirect("login")

    return render(request, "auth/login.html")


# ------------ DASHBOARD ------------------
def dashboard(request):
    if "firebase_user" not in request.session:
        return redirect("login")

    return render(request, "auth/dashboard.html")


# ------------ LOGOUT ------------------
def logout(request):
    request.session.flush()
    return redirect("login")
  
  
  
# ------------ FORGOT PASSWORD ------------------
def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")

        try:
            auth.send_password_reset_email(email)
            messages.success(request, "Password reset link sent to your email!")
            return redirect("forgot_password")
        except Exception as e:
            messages.error(request, "Error sending reset email: " + str(e))
            return redirect("forgot_password")

    return render(request, "auth/forgot_password.html")

