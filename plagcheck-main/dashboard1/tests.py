from image_detect import detect_ai_face_simple

# Simple usage - just get AI confidence percentage
ai_confidence = detect_ai_face_simple("Robot Examining Plagiarism Evidence.png")
print(f"This face is {ai_confidence}% likely to be AI-generated")

if ai_confidence > 50:
    print("🤖 Likely AI-generated face")
else:
    print("👤 Likely real human face")