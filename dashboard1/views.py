from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from .text_detect import highlight_html
from .image_detect import detect_ai_face
from PIL import Image
from io import BytesIO
from django.core.files.storage import FileSystemStorage
from .file_detect import extract_text
from dashboard1.models import UserProfile
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from dashboard1.models import UserProfile, ImageItem, UserPrediction
import hashlib
from dashboard1.models import PlagHistory
from dashboard1.models import ImageHistory
from dashboard1.models import UserProfile, PlagHistory, ImageHistory



@ensure_csrf_cookie
def dashboard(request):
    # require logged-in via session
    if not request.session.get("firebase_user"):
        return redirect("login")

    email = request.session.get("user_email")
    if not email:
        return redirect("login")

    # Ensure profile exists
    profile, _ = UserProfile.objects.get_or_create(
        email=email,
        defaults={"username": email.split("@")[0], "score": 0}
    )

    # Get 10 images (order or random)
    images = ImageItem.objects.all()[:10]
    if images.count() < 10:
        # fallback: if not seeded, create from hardcoded list
        demo_urls = [
            "https://th.bing.com/th/id/OIP.cW0wzJYojHH-xxW35Wj7dQHaHa?w=220&h=180&c=7&r=0&o=7&pid=1.7&rm=3",
            "https://th.bing.com/th/id/OIP.2_HdwRQYNoPvfyx_X77ESAAAAA?w=148&h=187&c=7&r=0&o=7&pid=1.7&rm=3",
            "https://th.bing.com/th/id/OIP.IaM8CpqbgQeegBKYt6P1JwHaHa?w=162&h=180&c=7&r=0&o=7&pid=1.7&rm=3",
            "https://th.bing.com/th/id/OIP.gjoCv4B7_tnGIrgNXKgUWQHaJh?w=138&h=180&c=7&r=0&o=7&pid=1.7&rm=3",
            "https://th.bing.com/th/id/OIP.iOJ3d7QnoKo7X0GrBQf97gHaHa?w=176&h=180&c=7&r=0&o=7&pid=1.7&rm=3",
            "https://th.bing.com/th/id/OIP.lRdJ2TGit0fLY_vXoSC_XQHaJh?w=148&h=150&c=6&o=7&pid=1.7&rm=3",
            "https://th.bing.com/th/id/OIP.rO8EaPzvD6lthD7aMWAhFwHaK0?w=117&h=180&c=7&r=0&o=7&pid=1.7&rm=3",
            "https://th.bing.com/th/id/OIP.AEmZ_Iz-wOtlT9KalmUWfAHaJQ?w=144&h=180&c=7&r=0&o=7&pid=1.7&rm=3",
        ]
        for i, u in enumerate(demo_urls):
            ImageItem.objects.get_or_create(image_url=u, defaults={"title": f"Demo {i+1}"})
        images = ImageItem.objects.all()[:10]

    # We also want to know which images user already voted on
    voted_image_ids = set(UserPrediction.objects.filter(email=email, image__in=images).values_list("image_id", flat=True))

    return render(request, "dashboard1/dashboard.html", {
        "username": profile.username,
        "email": profile.email,
        "score": profile.score,
        "images": images,
        "voted_image_ids": voted_image_ids,
    })







  

@csrf_exempt
def text_detect(request):
    context = {}

    # If redirected from /file with extracted text
    if request.session.get("extracted_text"):
        text = request.session.get("extracted_text")
        request.session.pop("extracted_text")
        context["text_input"] = text

        overall, highlight = highlight_html(text)
        context["overall"] = overall
        context["highlight"] = highlight

        # save history
        if request.session.get("user_email"):
            hashcode = hashlib.md5(text.encode("utf-8")).hexdigest()
            PlagHistory.objects.create(
                email=request.session["user_email"],
                hashcode=hashcode
            )

        return render(request, "dashboard1/text_detect.html", context)

    # Manual text submit
    if request.method == "POST":
        text = request.POST.get("text_input", "")
        if text.strip():
            overall, highlight = highlight_html(text)
            context.update({
                "text_input": text,
                "overall": overall,
                "highlight": highlight
            })

            # save history
            if request.session.get("user_email"):
                hashcode = hashlib.md5(text.encode("utf-8")).hexdigest()
                PlagHistory.objects.create(
                    email=request.session["user_email"],
                    hashcode=hashcode
                )

    return render(request, "dashboard1/text_detect.html", context)








def image_ai_detector(request):
    result = None

    if request.method == "POST" and request.FILES.get("image"):
        uploaded = request.FILES["image"]
        pil_img = Image.open(uploaded)

        # Convert to bytes for model
        img_bytes = BytesIO()
        pil_img.save(img_bytes, format="JPEG")
        img_bytes.seek(0)

        result = detect_ai_face(img_bytes)

        # Save History to DB
        if request.session.get("user_email"):
            hashcode = hashlib.md5(uploaded.read()).hexdigest()
            ImageHistory.objects.create(
                email=request.session["user_email"],
                hashcode=hashcode
            )

    return render(request, "dashboard1/image_detect.html", {"result": result})





@csrf_exempt
def file_extract(request):
    if request.method == "POST" and request.FILES.get("file_input"):
        uploaded_file = request.FILES["file_input"]

        fs = FileSystemStorage(location="tmp")  # temp folder
        filename = fs.save(uploaded_file.name, uploaded_file)
        file_path = fs.path(filename)

        extracted = extract_text(file_path)

        fs.delete(filename)  # delete temp file

        # Save extracted text in session
        request.session["extracted_text"] = extracted

        return redirect("/text")

    return render(request, "dashboard1/file_upload.html")


def portfolio(request):
    if not request.session.get("firebase_user"):
        return redirect("login")

    email = request.session.get("user_email")
    user_profile = UserProfile.objects.get(email=email)

    # fetch history for this user
    text_history = PlagHistory.objects.filter(email=email).order_by('-created_at')
    image_history = ImageHistory.objects.filter(email=email).order_by('-created_at')

    return render(request, "dashboard1/portfolio.html", {
        "username": user_profile.username,
        "email": user_profile.email,
        "score": user_profile.score,
        "text_history": text_history,
        "image_history": image_history
    })



from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import ImageItem, UserPrediction, UserProfile

@csrf_exempt
def submit_vote(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)

    if not request.session.get("firebase_user"):
        return JsonResponse({"ok": False, "error": "Auth required"}, status=403)

    email = request.session.get("user_email")
    image_id = request.POST.get('image_id')
    prediction = request.POST.get('prediction')   # Real or AI

    if not image_id or not prediction:
        return JsonResponse({"ok": False, "error": "Invalid form data"}, status=400)

    try:
        profile = UserProfile.objects.get(email=email)
        image = ImageItem.objects.get(id=image_id)
    except:
        return JsonResponse({"ok": False, "error": "Image or user not found"}, status=400)

    # Check duplicate vote
    if UserPrediction.objects.filter(email=email, image=image).exists():
        return JsonResponse({"ok": False, "error": "Already voted"}, status=400)

    # Save vote
    UserPrediction.objects.create(email=email, image=image, prediction=prediction)

    # update score based on true label
    if prediction == image.label:  # label = "Real" or "AI"
        profile.score += 10
    else:
        profile.score -= 10

    profile.save()
    return JsonResponse({"ok": True, "new_score": profile.score})



def leaderboard(request):
    leaders = UserProfile.objects.all().order_by('-score')   # Descending order by score
    return render(request, "dashboard1/leaderboard.html", {"leaders": leaders})