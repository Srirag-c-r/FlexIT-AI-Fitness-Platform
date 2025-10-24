# FlexIT Admin Dashboard - Setup Guide

## 🚀 Quick Start Guide

### Step 1: Install Dependencies
```bash
# Install required packages
pip install -r requirements.txt
```

### Step 2: First Time Setup
When you first run the admin dashboard, a **default admin account** will be automatically created:

**Default Admin Credentials:**
- **Username:** `admin`
- **Email:** `admin@flexit.com`
- **Password:** `FlexIT@Admin2024`

⚠️ **IMPORTANT:** Change the default password immediately after first login!

### Step 3: Run the Admin Dashboard
```bash
# Start the admin dashboard
ValueError: The truth value of a Series is ambiguous. Use a.empty, a.bool(), a.item(), a.any() or a.all().
Traceback:
File "D:\PROJECTINNCONTROL\UPDATED\almost\FlexIT\admin_dashboard.py", line 539, in <module>
    create_dashboard_ui()
File "D:\PROJECTINNCONTROL\UPDATED\almost\FlexIT\admin_dashboard.py", line 442, in create_dashboard_ui
    show_user_analytics_page(analytics, users_df)
File "D:\PROJECTINNCONTROL\UPDATED\almost\FlexIT\admin_dashboard_pages.py", line 36, in show_user_analytics_page
    if user_analytics['age_distribution']:
       ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
File "D:\SEM3_PROJECT\FlexIT\venv\Lib\site-packages\pandas\core\generic.py", line 1577, in __nonzero__
    raise ValueError(

```

### Step 4: Access the Dashboard
- **URL:** http://localhost:8501
- **Login:** Use the default credentials above
- **Change Password:** Click "Change Password" after login

---

## 🔐 Admin Authentication System

### Features
- **Secure Password Hashing:** PBKDF2 with 100,000 iterations
- **Session Management:** 8-hour session tokens with automatic expiry
- **Account Lockout:** 5 failed attempts = 30-minute lockout
- **Activity Logging:** Complete audit trail of admin actions
- **Role-based Access:** Admin and Super Admin roles

### Security Features
- **Password Requirements:** Minimum 8 characters
- **Session Validation:** Automatic session expiry and validation
- **Brute Force Protection:** Account lockout after failed attempts
- **Secure Storage:** Salted password hashes in database

---

## 👥 Managing Admin Accounts

### Method 1: Through the Dashboard (Recommended)
1. **Login** to the admin dashboard
2. **Expand** "Create New Admin Account" section on login page
3. **Fill in** the required details:
   - Username
   - Email
   - Password (min 8 characters)
   - Confirm Password
   - Role (admin/super_admin)
4. **Click** "Create Admin Account"

### Method 2: Command Line Tool
```bash
# Create new admin account
python create_admin.py

# List existing admin accounts
python create_admin.py --list

# Show help
python create_admin.py --help
```

### Method 3: Direct Database Access (Advanced)
```python
from admin_auth import admin_auth

# Create admin account programmatically
success, message = admin_auth.create_admin_account(
    username="newadmin",
    email="newadmin@flexit.com", 
    password="SecurePassword123",
    role="admin"
)
```

---

## 🎭 Admin Roles

### Admin Role
- **Dashboard Access:** Full analytics dashboard access
- **User Management:** View user analytics and data
- **System Monitoring:** Real-time system monitoring
- **Reports:** Generate and view reports

### Super Admin Role
- **All Admin Permissions:** Everything an admin can do
- **Account Management:** Create/modify other admin accounts
- **System Administration:** Database management, model retraining
- **Security Settings:** Modify security configurations

---

## 📊 Dashboard Features

### 1. Overview Dashboard
- **Key Metrics:** Users, workout plans, completion rates
- **Growth Trends:** User registration and engagement
- **System Status:** Database, ML models, API services

### 2. User Analytics
- **Demographics:** Age, gender, fitness level distributions
- **Behavior Analysis:** Workout patterns and preferences
- **Health Insights:** Cardiac conditions and safety metrics

### 3. AI/ML Performance
- **Model Metrics:** Accuracy, precision, recall tracking
- **NLP Analysis:** Sentiment and emotion model performance
- **Training Data:** Feature correlation and data quality

### 4. Workout Analytics
- **Plan Effectiveness:** Completion rates by plan type
- **Exercise Database:** 870+ exercise analytics
- **Timeline Analysis:** Daily completion trends

### 5. Feedback Intelligence
- **Sentiment Analysis:** Real-time sentiment distribution
- **Emotion Detection:** User emotional response patterns
- **Confidence Metrics:** Model confidence distributions

### 6. Nutrition Analytics
- **Gemini API Usage:** Cost tracking and optimization
- **Meal Plans:** Popular meal types and preferences
- **Usage Trends:** API call patterns and insights

### 7. Business Intelligence
- **KPI Tracking:** Engagement, conversion, retention
- **Revenue Analytics:** Growth projections and analysis
- **User Acquisition:** Funnel analysis and optimization

### 8. Advanced Analytics
- **User Segmentation:** K-means clustering analysis
- **Predictive Models:** Churn risk and success prediction
- **Feature Importance:** ML model insights

### 9. Real-time Monitoring
- **System Health:** Uptime, response times, errors
- **Live Activity:** Real-time user actions
- **Alert System:** Proactive monitoring and notifications

### 10. System Administration
- **Database Management:** Backup, optimization, exports
- **Model Management:** Retraining and version control
- **Configuration:** API settings and performance tuning

---

## 🔧 Configuration

### Database Configuration
The admin system uses the same SQLite database (`users.db`) as the main FlexIT application with additional tables:

- **admin_users:** Admin account information
- **admin_sessions:** Session management
- **admin_activity_log:** Activity audit trail

### Session Configuration
- **Session Duration:** 8 hours (configurable)
- **Auto Logout:** Sessions expire automatically
- **Concurrent Sessions:** Multiple sessions allowed per admin

### Security Configuration
- **Password Policy:** Minimum 8 characters (configurable)
- **Lockout Policy:** 5 attempts, 30-minute lockout (configurable)
- **Session Security:** Secure token generation and validation

---

## 🛠️ Troubleshooting

### Common Issues

#### 1. "Module not found" errors
```bash
# Ensure all dependencies are installed
pip install -r requirements.txt
```

#### 2. Database connection errors
```bash
# Check if users.db exists and is accessible
ls -la users.db

# If missing, run the main FlexIT app first to create database
streamlit run app.py
```

#### 3. Default admin not created
```bash
# Manually create admin using command line tool
python create_admin.py
```

#### 4. Session expired errors
- **Solution:** Simply login again - sessions expire after 8 hours

#### 5. Account locked errors
- **Solution:** Wait 30 minutes or contact another admin to unlock

### Debug Mode
```bash
# Run with debug information
streamlit run admin_dashboard.py --logger.level=debug
```

---

## 🔒 Security Best Practices

### For Administrators
1. **Change Default Password:** Immediately after first login
2. **Use Strong Passwords:** Minimum 12 characters with mixed case, numbers, symbols
3. **Regular Password Updates:** Change passwords every 90 days
4. **Secure Access:** Only access from trusted networks/devices
5. **Logout Properly:** Always use the logout button

### For System Administrators
1. **Regular Backups:** Backup the database regularly
2. **Monitor Activity:** Review admin activity logs
3. **Update Dependencies:** Keep all packages updated
4. **Access Control:** Limit admin account creation
5. **Network Security:** Use HTTPS in production

---

## 📈 Performance Optimization

### Dashboard Performance
- **Data Caching:** Dashboard caches data for better performance
- **Lazy Loading:** Charts load on-demand
- **Pagination:** Large datasets are paginated
- **Compression:** Data is compressed for faster loading

### Database Optimization
```python
# Regular database maintenance
# Run these commands periodically
VACUUM;
ANALYZE;
REINDEX;
```

### Memory Management
- **Model Loading:** ML models are loaded on-demand
- **Data Cleanup:** Old sessions are automatically cleaned
- **Cache Management:** Streamlit cache is managed automatically

---

## 🚀 Production Deployment

### Environment Variables
```bash
# Set production environment variables
export STREAMLIT_SERVER_PORT=8501
export STREAMLIT_SERVER_ADDRESS=0.0.0.0
export STREAMLIT_SERVER_ENABLE_CORS=false
export STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=true
```

### SSL/HTTPS Configuration
```bash
# Run with SSL (recommended for production)
streamlit run admin_dashboard.py \
  --server.port=443 \
  --server.sslCertFile=cert.pem \
  --server.sslKeyFile=key.pem
```

### Reverse Proxy Setup (Nginx)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8501;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## 📞 Support

### Getting Help
- **Documentation:** Check this guide and ADMIN_DASHBOARD_README.md
- **Logs:** Check Streamlit logs for error details
- **Database:** Use SQLite browser to inspect database
- **Community:** Streamlit community forums for general issues

### Reporting Issues
When reporting issues, include:
- **Error Message:** Full error message and stack trace
- **Steps to Reproduce:** Detailed steps to reproduce the issue
- **Environment:** OS, Python version, package versions
- **Screenshots:** Screenshots of the issue if applicable

---

## 🎉 You're All Set!

Your FlexIT Admin Dashboard is now ready to use! 

**Next Steps:**
1. **Login** with default credentials
2. **Change** the default password
3. **Create** additional admin accounts as needed
4. **Explore** the dashboard features
5. **Monitor** your FlexIT application analytics

**Dashboard URL:** http://localhost:8501

Happy analyzing! 🏋️‍♂️📊
