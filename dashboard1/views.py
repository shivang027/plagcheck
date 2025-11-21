from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from .text_detect import highlight_html
from .image_detect import detect_ai_face
from PIL import Image
from io import BytesIO
from django.core.files.storage import FileSystemStorage
from .file_detect import extract_text


def dashboard(request):
    # Check if user is logged in
    if not request.session.get("firebase_user"):
        return redirect("login")
    
    # Get user info from session
    user_info = {
        'email': request.session.get("user_email", "Email not available"),
        'username': request.session.get("user_email", "").split('@')[0] if request.session.get("user_email") else "User"
    }
    
    return render(request, "dashboard1/dashboard.html", {'user_info': user_info})



  

@csrf_exempt
def text_detect(request):
    context = {}

    # If redirected from /file (auto paste text)
    extracted_text = request.session.pop("extracted_text", None)
    if extracted_text:
        context["text_input"] = extracted_text

        # Auto analyze after file upload also
        overall, highlight = highlight_html(extracted_text)
        context["overall"] = overall
        context["highlight"] = highlight
        return render(request, "dashboard1/text_detect.html", context)

    # Manual text submission
    if request.method == "POST":
        text = request.POST.get("text_input", "")
        context["text_input"] = text

        if text.strip():
            overall, highlight = highlight_html(text)
            context["overall"] = overall
            context["highlight"] = highlight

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
