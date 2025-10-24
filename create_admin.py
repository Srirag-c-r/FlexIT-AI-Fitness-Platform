#!/usr/bin/env python3
"""
FlexIT Admin Account Creator
===========================
Command-line utility to create admin accounts for the FlexIT dashboard.
"""

import sys
import getpass
from admin_auth import admin_auth

def create_admin_cli():
    """Create admin account via command line interface"""
    print("🏋️‍♂️ FlexIT Admin Account Creator")
    print("=" * 40)
    
    try:
        # Get admin details
        username = input("👤 Enter admin username: ").strip()
        if not username:
            print("❌ Username cannot be empty")
            return False
        
        email = input("📧 Enter admin email: ").strip()
        if not email:
            print("❌ Email cannot be empty")
            return False
        
        # Get password securely
        password = getpass.getpass("🔒 Enter admin password: ")
        if not password:
            print("❌ Password cannot be empty")
            return False
        
        if len(password) < 8:
            print("❌ Password must be at least 8 characters long")
            return False
        
        confirm_password = getpass.getpass("🔒 Confirm admin password: ")
        if password != confirm_password:
            print("❌ Passwords do not match")
            return False
        
        # Get role
        print("\n🎭 Available roles:")
        print("1. admin - Standard admin access")
        print("2. super_admin - Full system access")
        
        role_choice = input("Select role (1 or 2): ").strip()
        if role_choice == "1":
            role = "admin"
        elif role_choice == "2":
            role = "super_admin"
        else:
            print("❌ Invalid role selection")
            return False
        
        # Create admin account
        print(f"\n🚀 Creating admin account for {username}...")
        success, message = admin_auth.create_admin_account(username, email, password, role)
        
        if success:
            print(f"✅ {message}")
            print(f"\n📋 Admin Account Details:")
            print(f"   Username: {username}")
            print(f"   Email: {email}")
            print(f"   Role: {role}")
            print(f"\n🔗 Access the admin dashboard at: http://localhost:8501")
            return True
        else:
            print(f"❌ {message}")
            return False
            
    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user")
        return False
    except Exception as e:
        print(f"❌ Error creating admin account: {str(e)}")
        return False

def show_existing_admins():
    """Show existing admin accounts"""
    print("\n👥 Existing Admin Accounts:")
    print("-" * 30)
    
    try:
        import sqlite3
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        c.execute("""
            SELECT username, email, role, is_active, created_at, last_login
            FROM admin_users
            ORDER BY created_at DESC
        """)
        
        admins = c.fetchall()
        
        if not admins:
            print("No admin accounts found.")
        else:
            for admin in admins:
                username, email, role, is_active, created_at, last_login = admin
                status = "🟢 Active" if is_active else "🔴 Inactive"
                last_login_str = last_login if last_login else "Never"
                
                print(f"👤 {username} ({email})")
                print(f"   Role: {role} | Status: {status}")
                print(f"   Created: {created_at} | Last Login: {last_login_str}")
                print()
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error retrieving admin accounts: {str(e)}")

def main():
    """Main function"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--list":
            show_existing_admins()
            return
        elif sys.argv[1] == "--help":
            print("FlexIT Admin Account Creator")
            print("\nUsage:")
            print("  python create_admin.py          - Create new admin account")
            print("  python create_admin.py --list   - List existing admin accounts")
            print("  python create_admin.py --help   - Show this help message")
            return
    
    # Default: create admin account
    success = create_admin_cli()
    
    if success:
        # Ask if user wants to see existing admins
        show_list = input("\n📋 Would you like to see all admin accounts? (y/n): ").strip().lower()
        if show_list in ['y', 'yes']:
            show_existing_admins()

if __name__ == "__main__":
    main()
