# ============================================
# File: hccvn-runtime/tools/fix_bom.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os
# Imports (VI): os
# Functions (EN): none
# Functions (VI): none
# Classes (EN): none
# Classes (VI): none
# Variables (EN): count
# Variables (VI): count
# ============================================
import os
count = 0
for root, dirs, files in os.walk('services'):
    for f in files:
        if f.endswith('.py'):
            p = os.path.join(root, f)
            with open(p, 'rb') as file:
                content = file.read()
            if content.startswith(b'\xef\xbb\xbf'):
                with open(p, 'wb') as file:
                    file.write(content[3:])
                count += 1
                print(f"✓ {p}")
print(f"\nFixed BOM in {count} files")