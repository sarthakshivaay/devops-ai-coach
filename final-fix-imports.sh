#!/bin/bash

# ============================================
# FINAL FIX - Clean All Authentication Imports
# ============================================

cd ~/devops-ai-coach-mac || exit 1

echo "🔧 FINAL FIX: Cleaning all authentication imports..."
echo "====================================================="
echo ""

# Fix each page systematically
fix_page() {
    local file="$1"
    local name=$(basename "$file")
    
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Fixing: $name"
    
    # Backup
    cp "$file" "${file}.backup.final"
    
    # Use Python to fix imports properly
    python3 << 'PYTHON_FIX'
import sys
import re

filename = sys.argv[1]

with open(filename, 'r') as f:
    content = f.read()

# Remove ALL old authentication imports
patterns_to_remove = [
    r'^from auth\.decorators import.*$',
    r'^from utils\.session_handler import.*login_required.*$',
    r'^from utils\.session_handler import.*require_role.*$',
]

for pattern in patterns_to_remove:
    content = re.sub(pattern, '', content, flags=re.MULTILINE)

# Find the line after "from pathlib import Path"
lines = content.split('\n')
new_lines = []
import_added = False

for i, line in enumerate(lines):
    new_lines.append(line)
    
    # Add correct import after pathlib import
    if 'from pathlib import Path' in line and not import_added:
        # Check if next few lines already have the import
        next_lines = '\n'.join(lines[i:i+5])
        if 'from utils.session_handler import require_login' not in next_lines:
            new_lines.append('')
            new_lines.append('from utils.session_handler import require_login, get_current_user')
            import_added = True

content = '\n'.join(new_lines)

# Remove any decorator usage
content = re.sub(r'@login_required\s*\n', '', content)
content = re.sub(r'@roles_required.*\n', '', content)

# Replace login_required() calls with require_login()
content = re.sub(r'\blogin_required\(\)', 'require_login()', content)

# Clean up multiple blank lines
content = re.sub(r'\n\n\n+', '\n\n', content)

with open(filename, 'w') as f:
    f.write(content)

print(f"  ✅ Fixed imports")

PYTHON_FIX "$file"
    
    echo ""
}

# Fix all pages
echo "Fixing all page files..."
echo ""

for file in dashboard/pages/*.py; do
    # Skip disabled files
    if [[ $(basename "$file") == _disabled_* ]]; then
        continue
    fi
    
    if [ -f "$file" ]; then
        fix_page "$file"
    fi
done

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ ALL PAGES FIXED!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🔄 RESTART STREAMLIT NOW:"
echo ""
echo "   pkill -f streamlit"
echo "   streamlit run dashboard/app.py"
echo ""
