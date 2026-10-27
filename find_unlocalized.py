from bs4 import BeautifulSoup
import re

with open(r'c:\Users\admin\Documents\Schenk Gateway\app\static\index.html', 'r', encoding='utf-8') as f:
    soup = BeautifulSoup(f.read(), 'html.parser')

# Check all tags with text
unlocalized = []
for tag in soup.find_all(True):
    if tag.name in ['script', 'style', 'code', 'pre', 'meta', 'title', 'link']:
        continue
    # If tag has direct text
    for content in tag.contents:
        if isinstance(content, str):
            t = content.strip()
            # Ignore empty strings, numbers, punctuation, short code
            if len(t) > 2 and not t.startswith('©') and not re.match(r'^[0-9\.\,\:\-\+\/€\$\s\%]+$', t) and not t.startswith('PF-SK'):
                # Check if tag or any parent has data-i18n
                has_i18n = tag.has_attr('data-i18n') or any(p.has_attr('data-i18n') for p in tag.parents if hasattr(p, 'has_attr'))
                if not has_i18n:
                    unlocalized.append((tag.name, t, str(tag)[:100]))

print(f"Found {len(unlocalized)} text elements without data-i18n:")
for name, text, snippet in unlocalized[:50]:
    print(f"[{name}] '{text}' -> {snippet}")
