from text_detect import highlight_html

text = """
Indian agriculture is diverse ranging from
impoverished farm villages to developed farms utilizing
modern agricultural technologies. Facility agriculture area in
China is expanding and is leading the world. However, its
ecosystem control technology is still immature, with low level
of intelligence. Promoting application of modern information
technology in agriculture will solve a series of problems facing
by farmers. Lack of exact information and communication
leads to the loss in production. Our paper is designed to
overcome these problems. This system provides an intelligent
monitoring platform framework and system structure for
facility agriculture ecosystem based on IOT. This will be a
catalyst for the transition from traditional farming to modern
farming. This also provides opportunity for creating new
technology and service development in IOT (internet of things)
farming application. The Internet of Things makes everything
connected. Over 50 years since independence, India has made
immense progress towards food productivity. The Indian
population has tripled, but food grain production more than
quadrupled there has thus been a substantial increase in
available food grain per ca-pita. Modern agriculture practices
have a great promise for the economic development of a
nation. So we have brought-in an innovative project for the
welfare of farmers and also for the farms. There are no day or
night restrictions. This is helpful at any time. 
"""

overall, highlighted = highlight_html(text)
print("AI Probability:", overall)
print(highlighted)

from file_detect import extract_text
file = "uploads/sample.pdf"     # any PDF / DOCX / TXT
text = extract_text(file)
print(text)
