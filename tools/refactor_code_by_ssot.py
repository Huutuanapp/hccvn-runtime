#!/usr/bin/env python3
# ============================================
# File: hccvn-runtime/tools/refactor_code_by_ssot.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, re, json, pathlib, typing
# Imports (VI): os, re, json, pathlib, typing
# Functions (EN): find_ssot_for_file, add_ssot_reference, main
# Functions (VI): find_ssot_for_file, add_ssot_reference, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): SSOT_MAP
# Variables (VI): SSOT_MAP
# ============================================
#!/usr/bin/env python3
#!/usr/bin/env python3
"""
Code Structure Refactoring by SSOT Governance

Map code modules to frozen SSOT documentation.
Enforce strict alignment: each service must reference its governing SSOT.
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Tuple

SSOT_MAP = {
    'DOMAIN_MODEL_FROZEN.md': [
        'core/domain',
        'services/business-licensing',
        'domains/',
    ],
    'AI_RUNTIME_FROZEN.md': [
        'services/ai-*',
        'core/runtime',
        'core/sandbox',
    ],
    'GOVERNANCE_FROZEN.md': [
        'core/governance',
        'services/audit',
        'services/policy',
    ],
    'RUNBOOK_FROZEN.md': [
        'ops/',
        'services/deployment',
    ],
    'API_INTEGRATION_FROZEN.md': [
        'services/gateway',
        'services/api',
        'core/contracts',
    ],
    'ARCHITECTURE_FROZEN.md': [
        'core/',
    ],
}

def find_ssot_for_file(file_path: str) -> str:
    """Determine which SSOT governs a code file."""
    for ssot, patterns in SSOT_MAP.items():
        for pattern in patterns:
            if pattern.endswith('*'):
                pattern = pattern[:-1]
            if pattern in file_path or file_path.startswith(pattern):
                return ssot
    return 'GOVERNANCE_FROZEN.md'  # default

def add_ssot_reference(file_path: str, ssot: str) -> bool:
    """Add SSOT reference as comment at top of code file."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        if 'GOVERNED_BY_SSOT' in content:
            return False  # already marked
        
        header = f'# GOVERNED_BY_SSOT: {ssot}\n'
        if file_path.endswith('.py'):
            header = f'"""\nGOVERNED_BY_SSOT: {ssot}\n"""\n'
        elif file_path.endswith(('.yaml', '.yml', '.json')):
            header = f'# GOVERNED_BY_SSOT: {ssot}\n'
        
        new_content = header + content
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return False

def main():
    root = Path('D:\\HCCVN-AI')
    code_dirs = ['core', 'services', 'domains', 'ops', 'governance']
    
    changes = []
    
    for code_dir in code_dirs:
        dir_path = root / code_dir
        if not dir_path.exists():
            continue
        
        for file_path in dir_path.rglob('*'):
            if file_path.is_file() and file_path.suffix in ('.py', '.yaml', '.yml', '.json', '.ts', '.js', '.sql'):
                relative_path = str(file_path.relative_to(root))
                ssot = find_ssot_for_file(relative_path)
                
                if add_ssot_reference(str(file_path), ssot):
                    changes.append({
                        'file': relative_path,
                        'ssot': ssot,
                        'status': 'MARKED'
                    })
    
    print(f"✅ Code refactoring complete: {len(changes)} files marked with SSOT references")
    
    # Save report
    report_path = root / 'docs' / '_analysis_code_ssot_mapping.json'
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(changes, f, indent=2)
    
    print(f"Report saved: {report_path}")
    
    # Summary by SSOT
    summary = {}
    for change in changes:
        ssot = change['ssot']
        summary[ssot] = summary.get(ssot, 0) + 1
    
    print("\n📊 SSOT Governance Coverage:")
    for ssot, count in sorted(summary.items()):
        print(f"  {ssot}: {count} files")

if __name__ == '__main__':
    main()