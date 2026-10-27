import re
import json

with open(r'c:\Users\admin\Documents\Schenk Gateway\app\static\index.html', 'r', encoding='utf-8') as f:
    html = f.read()

with open(r'c:\Users\admin\Documents\Schenk Gateway\app\static\js\app.js', 'r', encoding='utf-8') as f:
    js = f.read()

# Extract data-i18n keys from index.html
html_keys = set(re.findall(r'data-i18n=["\']([^"\']+)["\']', html))
html_placeholders = set(re.findall(r'data-i18n-placeholder=["\']([^"\']+)["\']', html))

# Extract translations dictionary from app.js
de_block = re.search(r'de:\s*\{(.*?)\},\s*en:\s*\{', js, re.DOTALL)
en_block = re.search(r'en:\s*\{(.*?)\}\s*\};', js, re.DOTALL)

de_keys = set(re.findall(r'([a-zA-Z0-9_]+):', de_block.group(1))) if de_block else set()
en_keys = set(re.findall(r'([a-zA-Z0-9_]+):', en_block.group(1))) if en_block else set()

print(f"Total HTML data-i18n keys: {len(html_keys)}")
print(f"Total HTML data-i18n-placeholder keys: {len(html_placeholders)}")
print(f"Total DE keys: {len(de_keys)}")
print(f"Total EN keys: {len(en_keys)}")

missing_in_de = (html_keys | html_placeholders) - de_keys
missing_in_en = (html_keys | html_placeholders) - en_keys
in_de_not_en = de_keys - en_keys
in_en_not_de = en_keys - de_keys

print("\n--- Missing in DE translations ---")
for k in sorted(missing_in_de):
    print("  ", k)

print("\n--- Missing in EN translations ---")
for k in sorted(missing_in_en):
    print("  ", k)

print("\n--- In DE but not in EN ---")
for k in sorted(in_de_not_en):
    print("  ", k)

print("\n--- In EN but not in DE ---")
for k in sorted(in_en_not_de):
    print("  ", k)
