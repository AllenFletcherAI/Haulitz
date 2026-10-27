with open(r'c:\Users\admin\Documents\Schenk Gateway\app\static\index.html', 'rb') as f:
    raw_html = f.read()

# Check for  (0xef 0xbf 0xbd in UTF-8 or \ufffd)
text_html = raw_html.decode('utf-8', errors='replace')
count_replacement = text_html.count('\ufffd')
print(f"Index.html replacement characters (\\ufffd): {count_replacement}")

with open(r'c:\Users\admin\Documents\Schenk Gateway\app\static\js\app.js', 'rb') as f:
    raw_js = f.read()

text_js = raw_js.decode('utf-8', errors='replace')
count_replacement_js = text_js.count('\ufffd')
print(f"App.js replacement characters (\\ufffd): {count_replacement_js}")

# Find lines with \ufffd in index.html
lines = text_html.splitlines()
for i, l in enumerate(lines, 1):
    if '\ufffd' in l:
        print(f"Line {i}: {repr(l[:100])}")
