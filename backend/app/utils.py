import re
def detect_language(text):
    zh=len(re.findall(r'[\u4e00-\u9fff]',text or '')); en=len(re.findall(r'[A-Za-z]',text or ''))
    return 'zh' if zh>=en else 'en'
