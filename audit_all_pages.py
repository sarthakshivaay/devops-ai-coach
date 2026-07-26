import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

print("=" * 80)
print("🔍 COMPREHENSIVE PAGE AUDIT - DevOps AI Coach")
print("=" * 80)

pages_dir = Path("dashboard/pages")
active_pages = sorted([p for p in pages_dir.glob("*.py") 
                       if not p.name.startswith("_disabled")])

audit_results = []

for page_path in active_pages:
    print(f"\n📄 Analyzing: {page_path.name}")
    print("-" * 80)
    
    with open(page_path, 'r', encoding='utf-8') as f:
        content = f.read()
        lines = content.split('\n')
    
    result = {
        "file": page_path.name,
        "lines": len(lines),
        "issues": [],
        "recommendations": [],
        "score": 10
    }
    
    # Check 1: Proper imports
    has_streamlit = "import streamlit as st" in content
    has_path_setup = "ROOT = Path(__file__)" in content or "sys.path" in content
    
    if not has_streamlit:
        result["issues"].append("❌ Missing streamlit import")
        result["score"] -= 2
    
    # Check 2: Authentication
    has_auth = any([
        "require_login()" in content,
        "login_required()" in content,
        "is_logged_in()" in content
    ])
    
    if not has_auth and page_path.name != "0_Login.py":
        result["issues"].append("⚠️ No authentication check found")
        result["score"] -= 3
    
    # Check 3: Page config
    has_page_config = "st.set_page_config" in content
    if not has_page_config:
        result["recommendations"].append("📝 Add st.set_page_config for better UX")
        result["score"] -= 1
    
    # Check 4: Error handling
    has_try_except = "try:" in content and "except" in content
    if not has_try_except:
        result["recommendations"].append("📝 Add error handling (try/except)")
        result["score"] -= 1
    
    # Check 5: Database queries
    has_db = "db.execute_query" in content or "from utils.db_postgres import db" in content
    if has_db:
        # Check if queries are in try/except
        if not has_try_except:
            result["issues"].append("⚠️ Database queries without error handling")
            result["score"] -= 2
    
    # Check 6: UI helpers
    has_ui_helper = "render_user_header()" in content
    if not has_ui_helper and page_path.name != "0_Login.py":
        result["recommendations"].append("📝 Consider adding render_user_header() for consistency")
    
    # Check 7: Docstring
    has_docstring = '"""' in content[:500]
    if not has_docstring:
        result["recommendations"].append("📝 Add module docstring")
    
    # Check 8: Code size (potential refactoring needed)
    if len(lines) > 300:
        result["recommendations"].append(f"📝 Large file ({len(lines)} lines) - consider refactoring")
    
    # Check 9: Hardcoded values
    if "localhost" in content or "127.0.0.1" in content.replace("'127.0.0.1'", ""):
        result["recommendations"].append("📝 Found hardcoded addresses - use environment variables")
    
    # Check 10: Auth system consistency
    if "from auth.decorators import" in content:
        result["recommendations"].append("💡 Uses OLD auth system - consider migrating to utils.session_handler")
    
    audit_results.append(result)
    
    # Print results
    print(f"📊 Lines of code: {result['lines']}")
    print(f"⭐ Quality Score: {result['score']}/10")
    
    if result["issues"]:
        print("\n🔴 ISSUES:")
        for issue in result["issues"]:
            print(f"  {issue}")
    
    if result["recommendations"]:
        print("\n🟡 RECOMMENDATIONS:")
        for rec in result["recommendations"]:
            print(f"  {rec}")
    
    if not result["issues"] and not result["recommendations"]:
        print("✅ No issues found - looks good!")

# Summary
print("\n" + "=" * 80)
print("📊 AUDIT SUMMARY")
print("=" * 80)

total_pages = len(audit_results)
avg_score = sum(r["score"] for r in audit_results) / total_pages
pages_with_issues = len([r for r in audit_results if r["issues"]])
pages_perfect = len([r for r in audit_results if r["score"] == 10])

print(f"\n📈 Overall Statistics:")
print(f"  Total Pages: {total_pages}")
print(f"  Average Score: {avg_score:.1f}/10")
print(f"  Pages with Issues: {pages_with_issues}")
print(f"  Perfect Pages: {pages_perfect}")

print(f"\n🏆 Top 5 Pages (by score):")
sorted_results = sorted(audit_results, key=lambda x: x["score"], reverse=True)
for i, result in enumerate(sorted_results[:5], 1):
    print(f"  {i}. {result['file']}: {result['score']}/10")

print(f"\n⚠️ Pages Needing Attention:")
needs_work = [r for r in sorted_results if r["score"] < 7]
if needs_work:
    for result in needs_work:
        print(f"  • {result['file']}: {result['score']}/10")
        if result["issues"]:
            print(f"    Issues: {len(result['issues'])}")
else:
    print("  ✅ All pages score 7+/10")

print("\n" + "=" * 80)
