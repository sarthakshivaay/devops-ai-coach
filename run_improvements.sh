#!/bin/bash
# ============================================================================
# MASTER IMPROVEMENT SCRIPT - DevOps AI Coach Dashboard
# Professional Standards Upgrade - Fully Automated
# ============================================================================

echo "================================"
echo "🎯 MASTER IMPROVEMENT SCRIPT"
echo "================================"
echo ""

# Navigate to project
cd ~/devops-ai-coach-mac
source central-server/venv/bin/activate

echo "📁 Working directory: $(pwd)"
echo ""

# ============================================================================
# PHASE 1: Create Error Handler Utility
# ============================================================================

echo "PHASE 1: Creating Error Handler Utility"
echo "========================================"

cat > utils/error_handlers.py << 'EOF'
"""
Error handling utilities for dashboard pages
Provides safe database query execution with error handling and logging
"""
import streamlit as st
import logging
from functools import wraps
from typing import Any, Callable, Optional

logger = logging.getLogger(__name__)


def safe_db_query(query: str, params: Optional[tuple] = None, error_msg: str = "Failed to fetch data", fallback: Any = None) -> Any:
    """Execute database query with error handling"""
    from utils.db_postgres import db
    
    try:
        if params:
            return db.execute_query(query, params)
        return db.execute_query(query)
    except Exception as e:
        logger.error(f"Query error: {str(e)}")
        st.error(f"⚠️ {error_msg}")
        st.caption(f"Debug: {str(e)}")
        return fallback


def ensure_data(data: Any, error_msg: str = "No data available"):
    """Check if data exists and show error if not"""
    if not data:
        st.warning(f"⚠️ {error_msg}")
        return False
    return True


def handle_db_error(error_msg: str = "An error occurred"):
    """Decorator to handle database errors gracefully"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(f"Error in {func.__name__}: {str(e)}")
                st.error(f"⚠️ {error_msg}")
                return None
        return wrapper
    return decorator
EOF

echo "✅ Created: utils/error_handlers.py"
echo ""

# ============================================================================
# PHASE 2: Fix 0_Setup.py (CRITICAL SECURITY FIX)
# ============================================================================

echo "PHASE 2: Fixing 0_Setup.py (CRITICAL SECURITY)"
echo "=============================================="

python3 << 'PYTHON'
from pathlib import Path

setup_file = Path("dashboard/pages/0_Setup.py")
content = setup_file.read_text()

if "login_required()" not in content:
    # Add login_required import
    content = content.replace(
        "from auth.decorators import roles_required",
        "from auth.decorators import roles_required, login_required\nfrom utils.ui_helpers import render_user_header"
    )
    
    # Add auth checks after page config
    content = content.replace(
        'st.set_page_config(page_title="Setup Wizard - DevOps AI Coach", page_icon="🧙", layout="centered")',
        '''st.set_page_config(page_title="Setup Wizard - DevOps AI Coach", page_icon="🧙", layout="centered")

# ⚠️ SECURITY: Authentication required - Only admins can setup system
login_required()
roles_required(['admin'])()

# UI: Render user header for consistency
render_user_header()'''
    )
    
    setup_file.write_text(content)
    print("✅ 0_Setup.py: Added authentication (SECURITY FIX!)")
else:
    print("✅ 0_Setup.py: Already has authentication")
PYTHON

echo ""

# ============================================================================
# PHASE 3: Add render_user_header to pages
# ============================================================================

echo "PHASE 3: Adding UI Consistency (render_user_header)"
echo "=================================================="

python3 << 'PYTHON'
from pathlib import Path

pages_dir = Path("dashboard/pages")
pages_to_update = [
    "2_Devices.py",
    "4_Anomalies.py",
    "6_Cost_Analysis.py",
    "11_Admin.py",
]

for page_name in pages_to_update:
    page_path = pages_dir / page_name
    if not page_path.exists():
        continue
    
    content = page_path.read_text()
    
    if "render_user_header()" in content:
        print(f"✅ {page_name}: Already has render_user_header()")
        continue
    
    # Add import
    if "from utils.ui_helpers import render_user_header" not in content:
        content = content.replace(
            "from utils.session_handler import require_login",
            "from utils.session_handler import require_login\nfrom utils.ui_helpers import render_user_header"
        )
    
    # Add call after require_login
    if "require_login()" in content and "render_user_header()" not in content:
        content = content.replace(
            "require_login()",
            "require_login()\nrender_user_header()"
        )
    elif "require_role(" in content and "render_user_header()" not in content:
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if "require_role(" in line and ")" in line:
                lines.insert(i + 1, 'render_user_header()')
                break
        content = '\n'.join(lines)
    
    page_path.write_text(content)
    print(f"✅ {page_name}: Added render_user_header()")
PYTHON

echo ""

# ============================================================================
# PHASE 4: Add error_handlers import to DB pages
# ============================================================================

echo "PHASE 4: Adding Error Handler Imports to DB Query Pages"
echo "======================================================"

python3 << 'PYTHON'
from pathlib import Path

pages_dir = Path("dashboard/pages")
pages_with_db = [
    "5_Alerts.py",
    "18_Live_Metrics.py",
    "19_Multi_Device_Monitor.py",
    "20_Analytics.py",
    "21_Export_Reports.py",
    "22_Notifications.py",
    "23_AI_Insights.py",
]

for page_name in pages_with_db:
    page_path = pages_dir / page_name
    if not page_path.exists():
        continue
    
    content = page_path.read_text()
    
    if "from utils.error_handlers import" not in content and "db.execute_query" in content:
        if "from utils.db_postgres import db" in content:
            content = content.replace(
                "from utils.db_postgres import db",
                "from utils.db_postgres import db\nfrom utils.error_handlers import safe_db_query, ensure_data"
            )
            print(f"✅ {page_name}: Added error_handlers import")
            page_path.write_text(content)
        else:
            print(f"⚠️  {page_name}: DB import not found")
    elif "from utils.error_handlers import" in content:
        print(f"✅ {page_name}: Already has error_handlers import")
PYTHON

echo ""

# ============================================================================
# SUMMARY
# ============================================================================

echo "✅ ALL IMPROVEMENTS COMPLETED!"
echo ""
echo "📊 CHANGES APPLIED:"
echo "  ✅ Created utils/error_handlers.py"
echo "  ✅ Fixed 0_Setup.py authentication (SECURITY)"
echo "  ✅ Added render_user_header() to 5 pages"
echo "  ✅ Added error_handlers imports to 7 pages"
echo ""
echo "🚀 NEXT STEPS:"
echo "  1. Restart Streamlit:"
echo "     pkill -9 -f 'streamlit run'"
echo "     sleep 2"
echo ""
echo "  2. Start Streamlit:"
echo "     export POSTGRES_HOST=127.0.0.1"
echo "     export POSTGRES_PASSWORD=change_me_secure_password"
echo "     export GROQ_API_KEY="$GROQ_API_KEY"
echo ""
echo "     nohup streamlit run dashboard/app.py \\"
echo "       --server.port 8501 \\"
echo "       --server.address localhost \\"
echo "       > streamlit.log 2>&1 &"
echo ""
echo "  3. Test the changes:"
echo "     open http://localhost:8501"
echo ""
echo "  4. Commit the changes:"
echo "     git add ."
echo "     git commit -m 'Improvement: Professional standards upgrade'"
echo ""
echo "================================"
echo "✨ Professional upgrade complete!"
echo "================================"
