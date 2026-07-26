"""
DevOps AI Coach - Startup Security Check
Run on every agent start
"""
import os
import sys
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

def run_security_check() -> bool:
    """Run security checks on startup"""
    issues = []
    
    # 1. Check .env file exists
    if not Path('.env').exists():
        issues.append("⚠️  .env file missing - copy from .env.example")
    
    # 2. Check .gitignore exists
    if not Path('.gitignore').exists():
        issues.append("⚠️  .gitignore missing - security risk!")
    else:
        with open('.gitignore') as f:
            content = f.read()
            if '.env' not in content:
                issues.append("⚠️  .env not in .gitignore - SECURITY RISK!")
            if 'data/' not in content and '*.db' not in content:
                issues.append("⚠️  Database files not protected")
    
    # 3. Check GROQ_API_KEY not hardcoded
    groq_key = os.getenv('GROQ_API_KEY', '')
    if groq_key and groq_key != 'your_groq_api_key_here':
        logger.info("✓ API key loaded from environment")
    else:
        issues.append("⚠️  GROQ_API_KEY not set or using placeholder")
    
    # 4. Check database directory
    db_path = Path('./data')
    if db_path.exists():
        logger.info(f"✓ Database directory: {db_path}")
    
    # Report
    if issues:
        logger.warning("=" * 60)
        logger.warning("SECURITY WARNINGS:")
        for issue in issues:
            logger.warning(issue)
        logger.warning("=" * 60)
        return False
    else:
        logger.info("✓ Security check passed")
        return True

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_security_check()
