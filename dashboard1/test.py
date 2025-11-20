from text_detect import highlight_html

text = """
DetectGPT tries to identify model-generated content.
But this method is outdated and modern AI requires stronger detection.
This sentence is definitely written by an AI model.
"""

overall, highlighted = highlight_html(text)
print("AI Probability:", overall)
print(highlighted)
