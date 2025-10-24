"""
FlexIT Admin Authentication System
=================================
Secure authentication system for admin dashboard access with role-based permissions.
"""

import sqlite3
import hashlib
import secrets
import streamlit as st
from datetime import datetime, timedelta
import os

class AdminAuthManager:
    """Manages admin authentication and authorization"""
    
    def __init__(self):
        self.db_path = 'users.db'
        self.init_admin_tables()
        self.create_default_admin()
    
    def init_admin_tables(self):
        """Initialize admin-specific database tables"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Create admin users table
        c.execute('''
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT DEFAULT 'admin',
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_login DATETIME,
            login_attempts INTEGER DEFAULT 0,
            locked_until DATETIME
        )
        ''')
        
        # Create admin sessions table
        c.execute('''
        CREATE TABLE IF NOT EXISTS admin_sessions (
            id INTEGER PRIMARY KEY,
            admin_id INTEGER NOT NULL,
            session_token TEXT UNIQUE NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            expires_at DATETIME NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            ip_address TEXT,
            user_agent TEXT,
            FOREIGN KEY (admin_id) REFERENCES admin_users (id)
        )
        ''')
        
        # Create admin activity log
        c.execute('''
        CREATE TABLE IF NOT EXISTS admin_activity_log (
            id INTEGER PRIMARY KEY,
            admin_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            ip_address TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (admin_id) REFERENCES admin_users (id)
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password, salt=None):
        """Hash password with salt"""
        if salt is None:
            salt = secrets.token_hex(32)
        
        # Use PBKDF2 for secure password hashing
        password_hash = hashlib.pbkdf2_hmac('sha256', 
                                          password.encode('utf-8'), 
                                          salt.encode('utf-8'), 
                                          100000)  # 100,000 iterations
        return password_hash.hex(), salt
    
    def create_default_admin(self):
        """Create default admin account if none exists"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Check if any admin exists
        c.execute("SELECT COUNT(*) FROM admin_users")
        admin_count = c.fetchone()[0]
        
        if admin_count == 0:
            # Create default admin account
            default_username = "admin"
            default_email = "admin@flexit.com"
            default_password = "FlexIT@Admin2024"  # Change this in production!
            
            password_hash, salt = self.hash_password(default_password)
            
            c.execute('''
                INSERT INTO admin_users (username, email, password_hash, salt, role)
                VALUES (?, ?, ?, ?, ?)
            ''', (default_username, default_email, password_hash, salt, 'super_admin'))
            
            conn.commit()
            print(f"✅ Default admin account created:")
            print(f"   Username: {default_username}")
            print(f"   Email: {default_email}")
            print(f"   Password: {default_password}")
            print(f"   ⚠️  IMPORTANT: Change the default password immediately!")
        
        conn.close()
    
    def authenticate_admin(self, username, password):
        """Authenticate admin user"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        try:
            # Get admin user
            c.execute('''
                SELECT id, username, email, password_hash, salt, role, is_active, 
                       login_attempts, locked_until
                FROM admin_users 
                WHERE username = ? OR email = ?
            ''', (username, username))
            
            admin = c.fetchone()
            
            if not admin:
                return False, "Invalid username or password"
            
            admin_id, admin_username, email, stored_hash, salt, role, is_active, login_attempts, locked_until = admin
            
            # Check if account is active
            if not is_active:
                return False, "Account is deactivated"
            
            # Check if account is locked
            if locked_until:
                lock_time = datetime.fromisoformat(locked_until)
                if datetime.now() < lock_time:
                    return False, f"Account locked until {lock_time.strftime('%Y-%m-%d %H:%M:%S')}"
            
            # Verify password
            password_hash, _ = self.hash_password(password, salt)
            
            if password_hash == stored_hash:
                # Successful login
                self.reset_login_attempts(admin_id)
                self.update_last_login(admin_id)
                self.log_admin_activity(admin_id, "LOGIN_SUCCESS", f"Successful login for {admin_username}")
                
                # Create session
                session_token = self.create_admin_session(admin_id)
                
                return True, {
                    'admin_id': admin_id,
                    'username': admin_username,
                    'email': email,
                    'role': role,
                    'session_token': session_token
                }
            else:
                # Failed login
                self.increment_login_attempts(admin_id)
                self.log_admin_activity(admin_id, "LOGIN_FAILED", f"Failed login attempt for {admin_username}")
                return False, "Invalid username or password"
                
        except Exception as e:
            return False, f"Authentication error: {str(e)}"
        finally:
            conn.close()
    
    def create_admin_session(self, admin_id):
        """Create admin session"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(hours=8)  # 8-hour session
        
        c.execute('''
            INSERT INTO admin_sessions (admin_id, session_token, expires_at)
            VALUES (?, ?, ?)
        ''', (admin_id, session_token, expires_at))
        
        conn.commit()
        conn.close()
        
        return session_token
    
    def validate_session(self, session_token):
        """Validate admin session"""
        if not session_token:
            return False, None
            
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        try:
            c.execute('''
                SELECT s.admin_id, s.expires_at, a.username, a.email, a.role, a.is_active
                FROM admin_sessions s
                JOIN admin_users a ON s.admin_id = a.id
                WHERE s.session_token = ? AND s.is_active = 1
            ''', (session_token,))
            
            result = c.fetchone()
            
            if not result:
                return False, None
            
            admin_id, expires_at, username, email, role, is_active = result
            
            # Check if session expired
            if datetime.now() > datetime.fromisoformat(expires_at):
                self.deactivate_session(session_token)
                return False, None
            
            # Check if admin is still active
            if not is_active:
                return False, None
            
            return True, {
                'admin_id': admin_id,
                'username': username,
                'email': email,
                'role': role
            }
            
        except Exception as e:
            return False, None
        finally:
            conn.close()
    
    def logout_admin(self, session_token):
        """Logout admin and deactivate session"""
        self.deactivate_session(session_token)
    
    def deactivate_session(self, session_token):
        """Deactivate admin session"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''
            UPDATE admin_sessions 
            SET is_active = 0 
            WHERE session_token = ?
        ''', (session_token,))
        
        conn.commit()
        conn.close()
    
    def increment_login_attempts(self, admin_id):
        """Increment failed login attempts"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''
            UPDATE admin_users 
            SET login_attempts = login_attempts + 1,
                locked_until = CASE 
                    WHEN login_attempts >= 4 THEN datetime('now', '+30 minutes')
                    ELSE locked_until
                END
            WHERE id = ?
        ''', (admin_id,))
        
        conn.commit()
        conn.close()
    
    def reset_login_attempts(self, admin_id):
        """Reset login attempts after successful login"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''
            UPDATE admin_users 
            SET login_attempts = 0, locked_until = NULL
            WHERE id = ?
        ''', (admin_id,))
        
        conn.commit()
        conn.close()
    
    def update_last_login(self, admin_id):
        """Update last login timestamp"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''
            UPDATE admin_users 
            SET last_login = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (admin_id,))
        
        conn.commit()
        conn.close()
    
    def log_admin_activity(self, admin_id, action, details=None):
        """Log admin activity"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''
            INSERT INTO admin_activity_log (admin_id, action, details)
            VALUES (?, ?, ?)
        ''', (admin_id, action, details))
        
        conn.commit()
        conn.close()
    
    def create_admin_account(self, username, email, password, role='admin'):
        """Create new admin account"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        try:
            # Check if username or email already exists
            c.execute('''
                SELECT COUNT(*) FROM admin_users 
                WHERE username = ? OR email = ?
            ''', (username, email))
            
            if c.fetchone()[0] > 0:
                return False, "Username or email already exists"
            
            # Hash password
            password_hash, salt = self.hash_password(password)
            
            # Create admin account
            c.execute('''
                INSERT INTO admin_users (username, email, password_hash, salt, role)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, email, password_hash, salt, role))
            
            conn.commit()
            return True, "Admin account created successfully"
            
        except Exception as e:
            return False, f"Error creating admin account: {str(e)}"
        finally:
            conn.close()
    
    def change_admin_password(self, admin_id, old_password, new_password):
        """Change admin password"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        try:
            # Get current password hash and salt
            c.execute('''
                SELECT password_hash, salt FROM admin_users WHERE id = ?
            ''', (admin_id,))
            
            result = c.fetchone()
            if not result:
                return False, "Admin not found"
            
            stored_hash, salt = result
            
            # Verify old password
            old_password_hash, _ = self.hash_password(old_password, salt)
            if old_password_hash != stored_hash:
                return False, "Current password is incorrect"
            
            # Hash new password
            new_password_hash, new_salt = self.hash_password(new_password)
            
            # Update password
            c.execute('''
                UPDATE admin_users 
                SET password_hash = ?, salt = ?
                WHERE id = ?
            ''', (new_password_hash, new_salt, admin_id))
            
            conn.commit()
            
            # Log activity
            self.log_admin_activity(admin_id, "PASSWORD_CHANGED", "Password changed successfully")
            
            return True, "Password changed successfully"
            
        except Exception as e:
            return False, f"Error changing password: {str(e)}"
        finally:
            conn.close()

# Initialize admin auth manager
admin_auth = AdminAuthManager()
