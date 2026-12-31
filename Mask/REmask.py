import re

text = "Contact Rahul at rahul@gmail.com or call 9441111111"

text = re.sub(
    r'[\w.-]+@[\w.-]+\.\w+',
    '[EMAIL MASKED]',
    text
)
text = re.sub(
    r'\b\d{10}\b',
    '[PHONE MASKED]',
    text
)
print(text)
