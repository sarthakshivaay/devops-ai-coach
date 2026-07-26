#!/bin/bash

cd ~/devops-ai-coach-mac

echo "Updating all pages to require login..."

# List of pages that need login
PAGES=(
    "2_Devices.py"
    "4_Anomalies.py"
    "5_Alerts.py"
    "6_Cost_Analysis.py"
    "18_Live_Metrics.py"
    "19_Multi_Device_Monitor.py"
    "20_Analytics.py"
    "21_Export_Reports.py"
    "22_Notifications.py"
    "23_AI_Insights.py"
)

# Add require_login() after imports in each file
for page in "${PAGES[@]}"; do
    FILE="dashboard/pages/$page"
    
    if [ -f "$FILE" ]; then
        echo "Updating $page..."
        
        # Check if already has session_handler import
        if ! grep -q "from utils.session_handler import require_login" "$FILE"; then
            # Add import after other utils imports
            sed -i '' '/from utils.ui_helpers import render_user_header/a\
from utils.session_handler import require_login
' "$FILE"
        fi
        
        # Add require_login() after render_user_header()
        if ! grep -q "require_login()" "$FILE"; then
            sed -i '' '/render_user_header()/a\
\
# Require login\
require_login()
' "$FILE"
        fi
    fi
done

echo "✅ All pages updated!"
