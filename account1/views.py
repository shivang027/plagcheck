from django.shortcuts import render, redirect
from django.contrib import messages
from plagcheck.firebase_config import auth   # import Firebase auth

# ------------ SIGNUP ------------------
def signup(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        # Check password match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("signup")

        # Check length manually
        if len(password) < 6:
            messages.error(request, "Password must be at least 6 characters long.")
            return redirect("signup")

        try:
            user = auth.create_user_with_email_and_password(email, password)
            messages.success(request, "Account created successfully!")
            return redirect("login")

        except Exception as e:
            error_msg = str(e)

            # Clean Firebase errors
            if "WEAK_PASSWORD" in error_msg:
                messages.error(request, "Password is too weak. Must be at least 6 characters.")
            elif "EMAIL_EXISTS" in error_msg:
                messages.error(request, "This email is already registered.")
            elif "INVALID_EMAIL" in error_msg:
                messages.error(request, "Invalid email address.")
            else:
                messages.error(request, "Signup failed. Please try again.")

            return redirect("signup")

    return render(request, "auth/register.html")



# ------------ LOGIN ------------------
from django.shortcuts import render, redirect
from django.contrib import messages
from dashboard1.models import UserProfile
import pyrebase

def login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user = auth.sign_in_with_email_and_password(email, password)

            user_info = auth.get_account_info(user['idToken'])
            user_email = user_info['users'][0].get('email')

            

            # Save in session
            request.session['firebase_user'] = user['idToken']
            request.session['user_email'] = user_email
            request.session.set_expiry(0)  
            request.session.modified = True

            # 🔥 Create profile in SQLite if not exists
            UserProfile.objects.get_or_create(
                email=user_email,
                defaults={
                    "username": user_email.split("@")[0],
                    "score": 0
                }
            )

            return redirect("dashboard")

        except Exception as e:
            
            messages.error(request, "Invalid email or password")
            return redirect("login")

    return render(request, "auth/login.html")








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


def toggle_theme(request):
    current = request.session.get('theme', 'light-theme')
    request.session['theme'] = 'dark-theme' if current == 'light-theme' else 'light-theme'
    return redirect(request.META.get('HTTP_REFERER', '/'))

