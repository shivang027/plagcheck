import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
import re

# Best free detector model (SOTA)
MODEL_NAME = "roberta-large-openai-detector"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)


def split_sentences(text):
    return re.split(r'(?<=[.!?]) +', text)


def predict_ai_percent(sentence):
    inputs = tokenizer(sentence, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        output = model(**inputs).logits

    probs = torch.softmax(output, dim=1)
    ai_prob = probs[0][1].item() * 100
    return round(ai_prob, 2)


def analyze_text(text):
    sentences = split_sentences(text)
    result = []
    all_p = []

    for s in sentences:
        ai_p = predict_ai_percent(s)
        result.append({"sentence": s, "ai_percent": ai_p})
        all_p.append(ai_p)

    overall = round(sum(all_p) / len(all_p), 2)
    return overall, result


def highlight_html(text):
    overall, analysis = analyze_text(text)

    html = ""
    for item in analysis:
        if item["ai_percent"] > 60:  # AI threshold
            html += f"<span style='color:red; font-weight:bold'>{item['sentence']}</span> "
        else:
            html += f"<span>{item['sentence']}</span> "

    return overall, html
