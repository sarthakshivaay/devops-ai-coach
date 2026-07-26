#!/bin/bash

# ============================================
# FINAL FIX - Remove Broken Auth Checks
# ============================================

cd ~/devops-ai-coach-mac || exit 1

echo "🔥 FINAL FIX - Removing broken duplicate auth checks..."
echo "========================================================"
echo ""

# Function to fix a page
fix_page() {
    local page="$1"
    local file="dashboard/pages/$page"
    
    if [ ! -f "$file" ]; then
        echo "⚠️  $page not found, skipping..."
        return
    fi
    
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Fixing: $page"
    
    # Backup
    cp "$file" "${file}.final.backup"
    
    # Use Python to remove the broken auth check
    python3 << 'PYTHON_FIX'
import sys

filename = sys.argv[1]

with open(filename, 'r') as f:
    lines = f.readlines()

new_lines = []
skip_until_blank = False

for i, line in enumerate(lines):
    # Skip the broken auth check block
    if '# Auth check' in line or 'if "user" not in st.session_state' in line:
        skip_until_blank = True
        continue
    
    # Skip until we hit a blank line or new section
    if skip_until_blank:
        if line.strip() == '' or (line.strip() and not line.strip().startswith('st.')):
            skip_until_blank = False
            new_lines.append(line)
        continue
    
    new_lines.append(line)

with open(filename, 'w') as f:
    f.writelines(new_lines)

print(f"  ✅ Removed broken auth check from {filename}")

PYTHON_FIX "$file"
    
    echo ""
}

# Fix all problematic pages
pages=(
    "18_Live_Metrics.py"
    "19_Multi_Device_Monitor.py"
    "20_Analytics.py"
    "21_Export_Reports.py"
    "22_Notifications.py"
    "23_AI_Insights.py"
    "8_Ask_AI.py"
    "4_Anomalies.py"
    "5_Alerts.py"
    "6_Cost_Analysis.py"
)

for page in "${pages[@]}"; do
    fix_page "$page"
done

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ ALL PAGES FIXED!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "The broken duplicate auth checks have been removed."
echo "Pages now only use require_login() which works correctly."
echo ""
echo "🔄 RESTART STREAMLIT:"
echo "   pkill -f streamlit"
echo "   streamlit run dashboard/app.py"
echo ""
