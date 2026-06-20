import os, re

dir_path = r'C:\Work\CertificationModule\templates'

classes_to_remove = [r'\bbg-white\b', r'\bbg-light\b', r'\btext-dark\b', r'\btable-light\b']

count = 0
for root, _, files in os.walk(dir_path):
    for f in files:
        if f.endswith('.html'):
            filepath = os.path.join(root, f)
            try:
                with open(filepath, 'r', encoding='utf-8') as file:
                    content = file.read()
            except Exception:
                continue
            
            orig_content = content
            
            # Remove specific classes
            def class_cleaner(match):
                cls = match.group(1)
                for c in classes_to_remove:
                    cls = re.sub(c, '', cls)
                cls = re.sub(r'\s+', ' ', cls).strip()
                return f'class="{cls}"' if cls else ''
            
            content = re.sub(r'class=\"([^\"]*)\"', class_cleaner, content)
            
            # Remove inline background white styles
            content = re.sub(r'background(?:-color)?\s*:\s*(?:white|#fff|#ffffff|#f8f9fa|transparent)\s*;?', '', content, flags=re.IGNORECASE)
            
            # Clean up empty style attributes
            content = re.sub(r'style=\"\s*\"', '', content)
            
            if orig_content != content:
                with open(filepath, 'w', encoding='utf-8') as file:
                    file.write(content)
                count += 1

print(f"Updated {count} HTML files successfully.")
