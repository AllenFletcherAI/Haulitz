with open(r'c:\Users\admin\Documents\Schenk Gateway\app\static\js\app.js', 'r', encoding='utf-8') as f:
    js = f.read()

import re

# Find where translations starts and ends
start_idx = js.find('const translations = {')
end_idx = js.find('let currentTheme = localStorage.getItem')

translations_js = js[start_idx:end_idx]

# Check syntax by running node or analyzing lines
import subprocess
test_js = "const translations = " + js[start_idx + len('const translations = '):end_idx] + "; console.log('Parsed successfully! DE keys:', Object.keys(translations.de).length, 'EN keys:', Object.keys(translations.en).length);"

with open('test_trans.js', 'w', encoding='utf-8') as tf:
    tf.write(test_js)

res = subprocess.run(['node', 'test_trans.js'], capture_output=True, text=True)
print("Node stdout:", res.stdout)
print("Node stderr:", res.stderr)
