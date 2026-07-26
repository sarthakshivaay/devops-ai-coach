"""
DevOps AI Coach - Security Manager
Encryption and data protection utilities
"""
import os
import hashlib
import logging
from typing import Optional
from cryptography.fernet import Fernet
from pathlib import Path

logger = logging.getLogger(__name__)

class SecurityManager:
    """Manage encryption and sensitive data protection"""
    
    def __init__(self):
        self.key_file = Path("./data/.encryption_key")
        self.encryption_key = self._get_or_create_key()
        self.cipher = Fernet(self.encryption_key) if self.encryption_key else None
    
    def _get_or_create_key(self) -> Optional[bytes]:
        """Get or create encryption key (stored locally, never committed)"""
        try:
            if self.key_file.exists():
                with open(self.key_file, 'rb') as f:
                    return f.read()
            else:
                # Generate new key
                key = Fernet.generate_key()
                self.key_file.parent.mkdir(parents=True, exist_ok=True)
                with open(self.key_file, 'wb') as f:
                    f.write(key)
                # Secure file permissions (Unix-like systems)
                os.chmod(self.key_file, 0o600)
                logger.info("✓ Encryption key generated")
                return key
        except Exception as e:
            logger.error(f"Error managing encryption key: {e}")
            return None
    
    def encrypt(self, data: str) -> str:
        """Encrypt sensitive data"""
        if not self.cipher:
            return data
        
        try:
            encrypted = self.cipher.encrypt(data.encode())
            return encrypted.decode()
        except Exception as e:
            logger.error(f"Encryption error: {e}")
            return data
    
    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        if not self.cipher:
            return encrypted_data
        
        try:
            decrypted = self.cipher.decrypt(encrypted_data.encode())
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption error: {e}")
            return encrypted_data
    
    def hash_sensitive_value(self, value: str) -> str:
        """One-way hash for sensitive values (can't be reversed)"""
        return hashlib.sha256(value.encode()).hexdigest()
    
    def sanitize_process_name(self, process_name: str) -> str:
        """Remove potentially sensitive info from process names"""
        # Remove file paths
        if '/' in process_name:
            process_name = process_name.split('/')[-1]
        
        # Remove common sensitive patterns
        sensitive_patterns = ['password', 'token', 'key', 'secret']
        for pattern in sensitive_patterns:
            if pattern.lower() in process_name.lower():
                return "[REDACTED]"
        
        return process_name
    
    def check_env_security(self) -> dict:
        """Audit environment security"""
        issues = []
        
        # Check .env file permissions
        env_file = Path(".env")
        if env_file.exists():
            stat = os.stat(env_file)
            if oct(stat.st_mode)[-3:] != '600':
                issues.append(".env file has insecure permissions")
        
        # Check if .gitignore exists
        gitignore = Path(".gitignore")
        if not gitignore.exists():
            issues.append(".gitignore file missing")
        else:
            with open(gitignore) as f:
                content = f.read()
                if '.env' not in content:
                    issues.append(".env not in .gitignore")
                if 'data/' not in content and '*.db' not in content:
                    issues.append("Database files not protected in .gitignore")
        
        return {
            'secure': len(issues) == 0,
            'issues': issues,
        }
