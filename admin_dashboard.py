"""
FlexIT Admin Dashboard - AI/ML Data Science Analytics Platform
============================================================
Comprehensive admin dashboard with advanced analytics, ML model monitoring,
user behavior analysis, and business intelligence for the FlexIT platform.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
import json
from datetime import datetime, timedelta
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import joblib
import warnings
from collections import Counter
import time

# Import FlexIT modules
from auth import init_db, get_all_users, delete_user, admin_create_user, admin_update_user, get_user_stats
from model import load_model
from nlp_models import model_manager
from admin_auth import admin_auth

# Import dashboard pages
from admin_dashboard_pages import (
    show_user_analytics_page,
    show_ml_performance_page,
    show_workout_analytics_page,
    show_feedback_intelligence_page,
    show_nutrition_analytics_page,
    show_business_intelligence_page,
    show_advanced_analytics_page,
    show_realtime_monitoring_page,
    show_system_admin_page
)

warnings.filterwarnings('ignore')

def show_user_management_page():
    """Comprehensive User Management Interface"""
    st.markdown("""
    <div class="section-header">
        <h2>👥 User Management</h2>
        <p>Add, edit, delete, and manage all FlexIT users</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get user statistics
    user_stats = get_user_stats()
    
    # User Statistics Cards
    st.markdown("### 📊 User Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{user_stats['total_users']}</div>
            <div class="metric-label">Total Users</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        active_users = len([u for u in user_stats['fitness_levels'].values() if u > 0])
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{active_users}</div>
            <div class="metric-label">Active Profiles</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        male_users = user_stats['genders'].get('Male', 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{male_users}</div>
            <div class="metric-label">Male Users</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        female_users = user_stats['genders'].get('Female', 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{female_users}</div>
            <div class="metric-label">Female Users</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Main User Management Interface
    tab1, tab2, tab3, tab4 = st.tabs(["👀 View Users", "➕ Add User", "✏️ Edit User", "📈 User Analytics"])
    
    with tab1:
        show_users_list()
    
    with tab2:
        show_add_user_form()
    
    with tab3:
        show_edit_user_form()
    
    with tab4:
        show_user_management_analytics(user_stats)

def show_users_list():
    """Display all users in a table with management options"""
    st.markdown("### 👥 All Users")
    
    # Get all users
    users = get_all_users()
    
    if not users:
        st.info("No users found in the database.")
        return
    
    # Search and filter options
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        search_term = st.text_input("🔍 Search users", placeholder="Search by username or email...")
    
    with col2:
        filter_goal = st.selectbox("Filter by Goal", 
                                 ["All"] + list(set([u['goal'] for u in users if u['goal']])))
    
    with col3:
        filter_fitness = st.selectbox("Filter by Fitness Level", 
                                    ["All"] + list(set([u['fitness_level'] for u in users if u['fitness_level']])))
    
    # Filter users based on search and filters
    filtered_users = users
    
    if search_term:
        filtered_users = [u for u in filtered_users 
                         if search_term.lower() in (u['username'] or '').lower() 
                         or search_term.lower() in (u['email'] or '').lower()]
    
    if filter_goal != "All":
        filtered_users = [u for u in filtered_users if u['goal'] == filter_goal]
    
    if filter_fitness != "All":
        filtered_users = [u for u in filtered_users if u['fitness_level'] == filter_fitness]
    
    st.write(f"**Showing {len(filtered_users)} of {len(users)} users**")
    
    # Display users in cards
    for i, user in enumerate(filtered_users):
        with st.container():
            st.markdown(f"""
            <div class="user-card">
                <div class="user-header">
                    <h4>👤 {user['username']}</h4>
                    <span class="user-id">ID: {user['id']}</span>
                </div>
                <div class="user-details">
                    <p><strong>Email:</strong> {user['email'] or 'Not provided'}</p>
                    <p><strong>Age:</strong> {user['age'] or 'Not provided'} | 
                       <strong>Gender:</strong> {user['gender'] or 'Not provided'}</p>
                    <p><strong>Goal:</strong> {user['goal'] or 'Not set'} | 
                       <strong>Fitness Level:</strong> {user['fitness_level'] or 'Not set'}</p>
                    <p><strong>Diet:</strong> {user['diet'] or 'No preference'}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Action buttons
            col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
            
            with col1:
                if st.button(f"✏️ Edit", key=f"edit_{user['id']}"):
                    st.session_state[f"edit_user_{user['id']}"] = True
                    st.rerun()
            
            with col2:
                if st.button(f"🗑️ Delete", key=f"delete_{user['id']}", type="secondary"):
                    st.session_state[f"confirm_delete_{user['id']}"] = True
                    st.rerun()
            
            with col3:
                if st.button(f"📊 Stats", key=f"stats_{user['id']}"):
                    st.session_state[f"show_stats_{user['id']}"] = True
                    st.rerun()
            
            # Handle delete confirmation
            if st.session_state.get(f"confirm_delete_{user['id']}", False):
                st.error(f"⚠️ Are you sure you want to delete user '{user['username']}'? This will remove all their data!")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"✅ Yes, Delete", key=f"confirm_yes_{user['id']}", type="primary"):
                        success, message = delete_user(user['id'])
                        if success:
                            st.success(f"✅ {message}")
                            st.session_state[f"confirm_delete_{user['id']}"] = False
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")
                
                with col2:
                    if st.button(f"❌ Cancel", key=f"confirm_no_{user['id']}"):
                        st.session_state[f"confirm_delete_{user['id']}"] = False
                        st.rerun()
            
            st.markdown("---")

def show_add_user_form():
    """Form to add a new user"""
    st.markdown("### ➕ Add New User")
    
    with st.form("add_user_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            username = st.text_input("Username*", placeholder="Enter username")
            email = st.text_input("Email*", placeholder="Enter email address")
            password = st.text_input("Password*", type="password", placeholder="Enter password")
            age = st.number_input("Age", min_value=10, max_value=100, value=None)
            gender = st.selectbox("Gender", ["", "Male", "Female", "Other"])
        
        with col2:
            height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=None)
            weight = st.number_input("Weight (kg)", min_value=30.0, max_value=200.0, value=None)
            fitness_level = st.selectbox("Fitness Level", 
                                       ["", "Beginner", "Intermediate", "Advanced"])
            goal = st.selectbox("Goal", 
                              ["", "Fat Loss", "Muscle Gain", "General Health", "Strength", "Endurance"])
            diet = st.selectbox("Diet Preference", 
                              ["", "No Specific Preference", "Vegetarian", "Vegan", "Keto", "Paleo"])
        
        cardiac_issue = st.checkbox("Has Cardiac Issues")
        equipment = st.text_area("Available Equipment", placeholder="List available equipment...")
        
        submitted = st.form_submit_button("➕ Create User", type="primary")
        
        if submitted:
            if not username or not email or not password:
                st.error("❌ Username, email, and password are required!")
            else:
                success, message = admin_create_user(
                    username=username,
                    email=email,
                    password=password,
                    age=age if age else None,
                    gender=gender if gender else None,
                    height=height if height else None,
                    weight=weight if weight else None,
                    fitness_level=fitness_level if fitness_level else None,
                    goal=goal if goal else None,
                    diet=diet if diet else None,
                    cardiac_issue=cardiac_issue,
                    equipment=equipment if equipment else None
                )
                
                if success:
                    st.success(f"✅ {message}")
                    st.balloons()
                else:
                    st.error(f"❌ {message}")

def show_edit_user_form():
    """Form to edit existing users"""
    st.markdown("### ✏️ Edit User")
    
    # Get all users for selection
    users = get_all_users()
    
    if not users:
        st.info("No users available to edit.")
        return
    
    # User selection
    user_options = {f"{user['username']} (ID: {user['id']})": user for user in users}
    selected_user_key = st.selectbox("Select User to Edit", list(user_options.keys()))
    
    if selected_user_key:
        selected_user = user_options[selected_user_key]
        
        with st.form("edit_user_form"):
            st.markdown(f"**Editing User: {selected_user['username']}**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                username = st.text_input("Username", value=selected_user['username'] or "")
                email = st.text_input("Email", value=selected_user['email'] or "")
                age = st.number_input("Age", min_value=10, max_value=100, 
                                    value=selected_user['age'] if selected_user['age'] else None)
                gender = st.selectbox("Gender", ["", "Male", "Female", "Other"], 
                                    index=["", "Male", "Female", "Other"].index(selected_user['gender'] or ""))
            
            with col2:
                height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, 
                                       value=selected_user['height'] if selected_user['height'] else None)
                weight = st.number_input("Weight (kg)", min_value=30.0, max_value=200.0, 
                                       value=selected_user['weight'] if selected_user['weight'] else None)
                fitness_levels = ["", "Beginner", "Intermediate", "Advanced"]
                fitness_level = st.selectbox("Fitness Level", fitness_levels,
                                           index=fitness_levels.index(selected_user['fitness_level'] or ""))
                goals = ["", "Fat Loss", "Muscle Gain", "General Health", "Strength", "Endurance"]
                goal = st.selectbox("Goal", goals,
                                  index=goals.index(selected_user['goal'] or ""))
            
            diets = ["", "No Specific Preference", "Vegetarian", "Vegan", "Keto", "Paleo"]
            diet = st.selectbox("Diet Preference", diets,
                              index=diets.index(selected_user['diet'] or ""))
            
            cardiac_issue = st.checkbox("Has Cardiac Issues", 
                                       value=selected_user['cardiac_issue'] or False)
            equipment = st.text_area("Available Equipment", 
                                   value=selected_user['equipment'] or "")
            
            submitted = st.form_submit_button("💾 Update User", type="primary")
            
            if submitted:
                success, message = admin_update_user(
                    user_id=selected_user['id'],
                    username=username if username != selected_user['username'] else None,
                    email=email if email != selected_user['email'] else None,
                    age=age if age != selected_user['age'] else None,
                    gender=gender if gender != selected_user['gender'] else None,
                    height=height if height != selected_user['height'] else None,
                    weight=weight if weight != selected_user['weight'] else None,
                    fitness_level=fitness_level if fitness_level != selected_user['fitness_level'] else None,
                    goal=goal if goal != selected_user['goal'] else None,
                    diet=diet if diet != selected_user['diet'] else None,
                    cardiac_issue=cardiac_issue if cardiac_issue != selected_user['cardiac_issue'] else None,
                    equipment=equipment if equipment != selected_user['equipment'] else None
                )
                
                if success:
                    st.success(f"✅ {message}")
                    st.balloons()
                else:
                    st.error(f"❌ {message}")

def show_user_management_analytics(user_stats):
    """Show user management analytics and charts"""
    st.markdown("### 📈 User Management Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Fitness Level Distribution
        if user_stats['fitness_levels']:
            fitness_df = pd.DataFrame(list(user_stats['fitness_levels'].items()), 
                                    columns=['Fitness Level', 'Count'])
            fig = px.pie(fitness_df, values='Count', names='Fitness Level', 
                        title="Users by Fitness Level",
                        color_discrete_sequence=['#3b82f6', '#6366f1', '#8b5cf6', '#ec4899'])
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#f1f5f9'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Goals Distribution
        if user_stats['goals']:
            goals_df = pd.DataFrame(list(user_stats['goals'].items()), 
                                  columns=['Goal', 'Count'])
            fig = px.bar(goals_df, x='Goal', y='Count', 
                        title="Users by Goal",
                        color='Count',
                        color_continuous_scale='viridis')
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#f1f5f9'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Gender Distribution
    if user_stats['genders']:
        st.markdown("#### Gender Distribution")
        gender_df = pd.DataFrame(list(user_stats['genders'].items()), 
                               columns=['Gender', 'Count'])
        fig = px.bar(gender_df, x='Gender', y='Count', 
                    title="Users by Gender",
                    color='Count',
                    color_continuous_scale='plasma')
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#f1f5f9'
        )
        st.plotly_chart(fig, use_container_width=True)

def show_admin_login():
    """Show admin login page with dark theme and high visibility"""
    # Dark theme login page CSS with maximum visibility
    st.markdown("""
    <style>
    /* Dark theme base */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%) !important;
        min-height: 100vh !important;
    }
    
    /* Login header - bright and visible */
    .login-header {
        background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        border: 2px solid rgba(59, 130, 246, 0.2);
    }
    
    .login-header h1 {
        color: white !important;
        font-weight: 800 !important;
        font-size: 2.5rem !important;
        margin-bottom: 0.5rem !important;
        text-shadow: 0 4px 8px rgba(0,0,0,0.5) !important;
        letter-spacing: -0.5px !important;
    }
    
    .login-header h3 {
        color: rgba(255, 255, 255, 0.95) !important;
        font-weight: 500 !important;
        margin: 0 !important;
        font-size: 1.2rem !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3) !important;
    }
    
    /* Form container - dark with bright accents */
    .stForm {
        background: rgba(30, 30, 60, 0.95) !important;
        padding: 2.5rem !important;
        border-radius: 20px !important;
        box-shadow: 0 12px 40px rgba(0,0,0,0.4) !important;
        border: 2px solid rgba(78, 205, 196, 0.3) !important;
        margin-bottom: 2rem !important;
        backdrop-filter: blur(10px) !important;
    }
    
    /* Form labels - bright and visible */
    .stTextInput label, .stSelectbox label {
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        margin-bottom: 0.8rem !important;
        display: block !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.5) !important;
    }
    
    /* Text inputs - high contrast */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.95) !important;
        color: #1a1a2e !important;
        border: 3px solid #3b82f6 !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        font-size: 1.1rem !important;
        font-weight: 500 !important;
        width: 100% !important;
        box-sizing: border-box !important;
        transition: all 0.3s ease !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.3) !important;
        outline: none !important;
        background: white !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #666 !important;
        opacity: 0.8 !important;
        font-style: italic !important;
    }
    
    /* Buttons - vibrant and clickable */
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 1rem 2rem !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        width: 100% !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #6366f1 0%, #3b82f6 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.5) !important;
    }
    
    /* Expander styling - dark theme */
    .streamlit-expanderHeader {
        background: rgba(30, 30, 60, 0.9) !important;
        color: white !important;
        border: 2px solid rgba(59, 130, 246, 0.5) !important;
        border-radius: 12px !important;
        padding: 1.2rem !important;
        font-weight: 600 !important;
        margin-bottom: 1rem !important;
        transition: all 0.3s ease !important;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: #3b82f6 !important;
        background: rgba(59, 130, 246, 0.1) !important;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.2) !important;
    }
    
    .streamlit-expanderContent {
        background: rgba(30, 30, 60, 0.95) !important;
        border: 2px solid rgba(59, 130, 246, 0.3) !important;
        border-top: none !important;
        border-radius: 0 0 12px 12px !important;
        padding: 1.5rem !important;
        margin-top: -1rem !important;
    }
    
    /* Selectbox styling - dark theme */
    .stSelectbox > div > div > div {
        background: rgba(255, 255, 255, 0.95) !important;
        color: #1a1a2e !important;
        border: 3px solid #3b82f6 !important;
        border-radius: 12px !important;
        font-weight: 500 !important;
    }
    
    /* Alert styling - dark theme with high contrast */
    .stSuccess {
        background: rgba(76, 175, 80, 0.2) !important;
        color: #a5d6a7 !important;
        border: 2px solid #4caf50 !important;
        border-left: 6px solid #4caf50 !important;
        border-radius: 12px !important;
        padding: 1.2rem !important;
        box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3) !important;
    }
    
    .stError {
        background: rgba(244, 67, 54, 0.2) !important;
        color: #ffcdd2 !important;
        border: 2px solid #ef4444 !important;
        border-left: 6px solid #ef4444 !important;
        border-radius: 12px !important;
        padding: 1.2rem !important;
        box-shadow: 0 4px 15px rgba(244, 67, 54, 0.3) !important;
    }
    
    .stWarning {
        background: rgba(245, 158, 11, 0.2) !important;
        color: #fef3c7 !important;
        border: 2px solid #f59e0b !important;
        border-left: 6px solid #f59e0b !important;
        border-radius: 12px !important;
        padding: 1.2rem !important;
        box-shadow: 0 4px 15px rgba(245, 158, 11, 0.3) !important;
    }
    
    .stInfo {
        background: rgba(33, 150, 243, 0.2) !important;
        color: #bbdefb !important;
        border: 2px solid #2196f3 !important;
        border-left: 6px solid #2196f3 !important;
        border-radius: 12px !important;
        padding: 1.2rem !important;
        box-shadow: 0 4px 15px rgba(33, 150, 243, 0.3) !important;
    }
    
    /* Headers and text - bright on dark */
    .stMarkdown h2, .stMarkdown h3 {
        color: white !important;
        font-weight: 700 !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.5) !important;
    }
    
    .stMarkdown p, .stMarkdown div, .stMarkdown span {
        color: rgba(255, 255, 255, 0.9) !important;
    }
    
    /* Professional Admin Sidebar Styling */
    section[data-testid="stSidebar"][aria-expanded="true"] {
        width: 320px !important;
        min-width: 320px !important;
        max-width: 320px !important;
        flex-shrink: 0 !important;
        height: 100vh !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        box-sizing: border-box !important;
        position: relative !important;
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%) !important;
        border-right: 3px solid #334155 !important;
        box-shadow: 4px 0 20px rgba(0, 0, 0, 0.15) !important;
        backdrop-filter: blur(10px) !important;
    }

    /* Professional Admin Sidebar Content */
    section[data-testid="stSidebar"] div[data-testid="stSidebarContent"] {
        height: auto !important;
        min-height: 100% !important;
        padding: 1.5rem 1.25rem !important;
        background: transparent !important;
    }

    /* Admin Sidebar Headers */
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #f1f5f9 !important;
        font-weight: 700 !important;
        margin-bottom: 1rem !important;
        padding-bottom: 0.5rem !important;
        border-bottom: 2px solid #334155 !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
    }

    section[data-testid="stSidebar"] .stMarkdown h1 {
        font-size: 1.5rem !important;
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        background-clip: text !important;
    }

    /* Elegant Admin Sidebar Navigation Buttons */
    section[data-testid="stSidebar"] .stButton > button {
        width: 100% !important;
        margin: 0.4rem 0 !important;
        padding: 1rem 1.25rem !important;
        background: rgba(248, 250, 252, 0.03) !important;
        border: 1px solid rgba(148, 163, 184, 0.1) !important;
        border-radius: 16px !important;
        color: #cbd5e1 !important;
        font-weight: 500 !important;
        font-size: 0.875rem !important;
        text-align: left !important;
        transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94) !important;
        box-shadow: 
            0 1px 3px rgba(0, 0, 0, 0.12),
            0 1px 2px rgba(0, 0, 0, 0.24),
            inset 0 1px 0 rgba(255, 255, 255, 0.05) !important;
        position: relative !important;
        overflow: hidden !important;
        backdrop-filter: blur(8px) !important;
    }

    section[data-testid="stSidebar"] .stButton > button::before {
        content: '' !important;
        position: absolute !important;
        top: 0 !important;
        left: 0 !important;
        right: 0 !important;
        bottom: 0 !important;
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(99, 102, 241, 0.05) 100%) !important;
        opacity: 0 !important;
        transition: opacity 0.3s ease !important;
        border-radius: 16px !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(59, 130, 246, 0.08) !important;
        border-color: rgba(59, 130, 246, 0.2) !important;
        color: #f1f5f9 !important;
        transform: translateY(-1px) !important;
        box-shadow: 
            0 4px 12px rgba(59, 130, 246, 0.15),
            0 2px 4px rgba(0, 0, 0, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.1) !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover::before {
        opacity: 1 !important;
    }

    /* Admin Sidebar Scrollbar */
    section[data-testid="stSidebar"]::-webkit-scrollbar {
        width: 8px !important;
    }

    section[data-testid="stSidebar"]::-webkit-scrollbar-track {
        background: rgba(51, 65, 85, 0.3) !important;
        border-radius: 4px !important;
    }

    section[data-testid="stSidebar"]::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #3b82f6 0%, #6366f1 100%) !important;
        border-radius: 4px !important;
        transition: all 0.3s ease !important;
    }

    section[data-testid="stSidebar"]::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #6366f1 0%, #8b5cf6 100%) !important;
    }

    /* User Management Styling */
    .section-header {
        background: linear-gradient(135deg, #1e293b 0%, #334155 100%) !important;
        padding: 2rem !important;
        border-radius: 16px !important;
        margin-bottom: 2rem !important;
        border: 1px solid #475569 !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3) !important;
    }

    .section-header h2 {
        color: #f1f5f9 !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.5rem !important;
        background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        background-clip: text !important;
    }

    .section-header p {
        color: #cbd5e1 !important;
        font-size: 1.1rem !important;
        margin: 0 !important;
        opacity: 0.9 !important;
    }

    .metric-card {
        background: linear-gradient(135deg, #1e293b 0%, #334155 100%) !important;
        padding: 1.5rem !important;
        border-radius: 12px !important;
        border: 1px solid #475569 !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2) !important;
        text-align: center !important;
        transition: all 0.3s ease !important;
    }

    .metric-card:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.2) !important;
        border-color: #3b82f6 !important;
    }

    .metric-value {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        color: #3b82f6 !important;
        margin-bottom: 0.5rem !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
    }

    .metric-label {
        color: #cbd5e1 !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
        opacity: 0.8 !important;
    }

    .user-card {
        background: linear-gradient(135deg, #1e293b 0%, #334155 100%) !important;
        padding: 1.5rem !important;
        border-radius: 12px !important;
        border: 1px solid #475569 !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2) !important;
        margin-bottom: 1rem !important;
        transition: all 0.3s ease !important;
    }

    .user-card:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.15) !important;
        border-color: #3b82f6 !important;
    }

    .user-header {
        display: flex !important;
        justify-content: space-between !important;
        align-items: center !important;
        margin-bottom: 1rem !important;
        padding-bottom: 0.5rem !important;
        border-bottom: 1px solid #475569 !important;
    }

    .user-header h4 {
        color: #f1f5f9 !important;
        font-size: 1.2rem !important;
        font-weight: 600 !important;
        margin: 0 !important;
    }

    .user-id {
        background: #3b82f6 !important;
        color: white !important;
        padding: 0.25rem 0.75rem !important;
        border-radius: 20px !important;
        font-size: 0.8rem !important;
        font-weight: 500 !important;
    }

    .user-details p {
        color: #cbd5e1 !important;
        margin: 0.5rem 0 !important;
        font-size: 0.9rem !important;
        line-height: 1.4 !important;
    }

    .user-details strong {
        color: #f1f5f9 !important;
        font-weight: 600 !important;
    }

    /* Key icon styling */
    .stForm::before {
        content: "🔐";
        font-size: 3rem;
        display: block;
        text-align: center;
        margin-bottom: 1rem;
        filter: drop-shadow(0 4px 8px rgba(0,0,0,0.3));
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Login header
    st.markdown("""
    <div class="login-header">
        <h1>🏋️‍♂️ FlexIT Admin Dashboard</h1>
        <h3>🔐 Admin Login Required</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Login form
    with st.form("admin_login_form"):
        st.subheader("🔑 Admin Login")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            username = st.text_input("👤 Username or Email", placeholder="Enter your username or email")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
            
            login_button = st.form_submit_button("🚀 Login to Dashboard", use_container_width=True)
            
            if login_button:
                if username and password:
                    success, result = admin_auth.authenticate_admin(username, password)
                    
                    if success:
                        # Store admin session in Streamlit session state
                        st.session_state.admin_logged_in = True
                        st.session_state.admin_user = result
                        st.session_state.admin_session_token = result['session_token']
                        st.success("✅ Login successful! Redirecting to dashboard...")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error(f"❌ Login failed: {result}")
                else:
                    st.warning("⚠️ Please enter both username and password")
    
    # Default admin credentials info
    st.markdown("---")
    with st.expander("🔧 Default Admin Credentials (First Time Setup)"):
        st.info("""
        **Default Admin Account:**
        - **Username:** `admin`
        - **Email:** `admin@flexit.com`
        - **Password:** `FlexIT@Admin2024`
        
        ⚠️ **IMPORTANT:** Change the default password immediately after first login!
        """)
    
    # Admin account creation
    st.markdown("---")
    with st.expander("➕ Create New Admin Account"):
        with st.form("create_admin_form"):
            st.subheader("Create New Admin Account")
            
            new_username = st.text_input("Username", placeholder="Enter new admin username")
            new_email = st.text_input("Email", placeholder="Enter admin email")
            new_password = st.text_input("Password", type="password", placeholder="Enter secure password")
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm password")
            role = st.selectbox("Role", ["admin", "super_admin"], index=0)
            
            create_button = st.form_submit_button("Create Admin Account")
            
            if create_button:
                if new_username and new_email and new_password and confirm_password:
                    if new_password != confirm_password:
                        st.error("❌ Passwords do not match")
                    elif len(new_password) < 8:
                        st.error("❌ Password must be at least 8 characters long")
                    else:
                        success, message = admin_auth.create_admin_account(new_username, new_email, new_password, role)
                        if success:
                            st.success(f"✅ {message}")
                        else:
                            st.error(f"❌ {message}")
                else:
                    st.warning("⚠️ Please fill in all fields")

def check_admin_session():
    """Check if admin is logged in and session is valid"""
    if not st.session_state.get('admin_logged_in', False):
        return False
    
    session_token = st.session_state.get('admin_session_token')
    if not session_token:
        return False
    
    # Validate session
    valid, admin_data = admin_auth.validate_session(session_token)
    
    if valid:
        # Update session state with latest admin data
        st.session_state.admin_user = admin_data
        return True
    else:
        # Clear invalid session
        st.session_state.admin_logged_in = False
        st.session_state.admin_user = None
        st.session_state.admin_session_token = None
        return False

def show_admin_header():
    """Show admin header with user info and logout"""
    admin_user = st.session_state.get('admin_user', {})
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"""
        <div style="padding: 0.5rem;">
            <h4>👋 Welcome, {admin_user.get('username', 'Admin')}</h4>
            <small>Role: {admin_user.get('role', 'admin').title()} | Last Login: {datetime.now().strftime('%Y-%m-%d %H:%M')}</small>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if st.button("🔧 Change Password"):
            st.session_state.show_change_password = True
    
    with col3:
        if st.button("🚪 Logout"):
            # Logout admin
            session_token = st.session_state.get('admin_session_token')
            if session_token:
                admin_auth.logout_admin(session_token)
            
            # Clear session state
            st.session_state.admin_logged_in = False
            st.session_state.admin_user = None
            st.session_state.admin_session_token = None
            st.success("✅ Logged out successfully!")
            time.sleep(1)
            st.rerun()

def show_change_password_modal():
    """Show change password modal"""
    if st.session_state.get('show_change_password', False):
        st.markdown("---")
        st.subheader("🔒 Change Password")
        
        with st.form("change_password_form"):
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_new_password = st.text_input("Confirm New Password", type="password")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.form_submit_button("✅ Change Password"):
                    if current_password and new_password and confirm_new_password:
                        if new_password != confirm_new_password:
                            st.error("❌ New passwords do not match")
                        elif len(new_password) < 8:
                            st.error("❌ New password must be at least 8 characters long")
                        else:
                            admin_id = st.session_state.admin_user['admin_id']
                            success, message = admin_auth.change_admin_password(admin_id, current_password, new_password)
                            
                            if success:
                                st.success(f"✅ {message}")
                                st.session_state.show_change_password = False
                                time.sleep(2)
                                st.rerun()
                            else:
                                st.error(f"❌ {message}")
                    else:
                        st.warning("⚠️ Please fill in all fields")
            
            with col2:
                if st.form_submit_button("❌ Cancel"):
                    st.session_state.show_change_password = False
                    st.rerun()

class FlexITAdminDashboard:
    """Comprehensive Admin Dashboard for FlexIT AI Platform"""
    
    def __init__(self):
        self.db_path = 'users.db'
        init_db()
        
    def get_database_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def load_data(self):
        """Load all necessary data for dashboard"""
        conn = self.get_database_connection()
        
        # Load all tables
        users_df = pd.read_sql_query("SELECT * FROM users", conn)
        workout_plans_df = pd.read_sql_query("SELECT * FROM workout_plans", conn)
        completions_df = pd.read_sql_query("SELECT * FROM workout_completions", conn)
        feedback_df = pd.read_sql_query("SELECT * FROM feedback_analysis", conn)
        
        conn.close()
        
        return users_df, workout_plans_df, completions_df, feedback_df
    
    def load_training_data(self):
        """Load ML training dataset"""
        try:
            return pd.read_csv('dataset/smarttrain.csv')
        except:
            return pd.DataFrame()
    
    def load_exercise_data(self):
        """Load exercise database"""
        try:
            with open('workout/dist/exercises.json', 'r') as f:
                return json.load(f)
        except:
            return []

class DashboardAnalytics:
    """Analytics engine for dashboard metrics"""
    
    def __init__(self, dashboard):
        self.dashboard = dashboard
        
    def user_demographics_analysis(self, users_df):
        """Comprehensive user demographics analysis"""
        if users_df.empty:
            return {}
            
        analytics = {
            'total_users': len(users_df),
            'age_distribution': users_df['age'].describe() if 'age' in users_df.columns else {},
            'gender_distribution': users_df['gender'].value_counts().to_dict() if 'gender' in users_df.columns else {},
            'fitness_level_distribution': users_df['fitness_level'].value_counts().to_dict() if 'fitness_level' in users_df.columns else {},
            'goal_distribution': users_df['goal'].value_counts().to_dict() if 'goal' in users_df.columns else {},
            'equipment_distribution': users_df['equipment'].value_counts().to_dict() if 'equipment' in users_df.columns else {},
            'cardiac_issue_percentage': (users_df['cardiac_issue'].sum() / len(users_df) * 100) if 'cardiac_issue' in users_df.columns else 0
        }
        
        return analytics
    
    def workout_plan_analytics(self, workout_plans_df, completions_df):
        """Analyze workout plan effectiveness"""
        if workout_plans_df.empty:
            return {}
            
        # Plan distribution
        plan_distribution = workout_plans_df['plan'].value_counts().to_dict()
        
        # Completion rates by plan
        completion_rates = {}
        if not completions_df.empty:
            for plan in plan_distribution.keys():
                plan_ids = workout_plans_df[workout_plans_df['plan'] == plan]['id'].tolist()
                total_days = len(plan_ids) * 7  # Assuming 7-day plans
                completed_days = len(completions_df[completions_df['workout_plan_id'].isin(plan_ids)])
                completion_rates[plan] = (completed_days / total_days * 100) if total_days > 0 else 0
        
        return {
            'plan_distribution': plan_distribution,
            'completion_rates': completion_rates,
            'total_plans_created': len(workout_plans_df),
            'avg_completion_rate': np.mean(list(completion_rates.values())) if completion_rates else 0
        }
    
    def feedback_sentiment_analysis(self, feedback_df):
        """Analyze feedback sentiment patterns"""
        if feedback_df.empty:
            return {}
            
        sentiment_dist = feedback_df['sentiment_label'].value_counts().to_dict() if 'sentiment_label' in feedback_df.columns else {}
        emotion_dist = feedback_df['emotion_label'].value_counts().to_dict() if 'emotion_label' in feedback_df.columns else {}
        
        avg_sentiment_confidence = feedback_df['sentiment_confidence'].mean() if 'sentiment_confidence' in feedback_df.columns else 0
        avg_emotion_confidence = feedback_df['emotion_confidence'].mean() if 'emotion_confidence' in feedback_df.columns else 0
        
        return {
            'sentiment_distribution': sentiment_dist,
            'emotion_distribution': emotion_dist,
            'avg_sentiment_confidence': avg_sentiment_confidence,
            'avg_emotion_confidence': avg_emotion_confidence,
            'total_feedback_entries': len(feedback_df)
        }
    
    def ml_model_performance(self):
        """Analyze ML model performance metrics"""
        try:
            # Load training data for model evaluation
            training_data = self.dashboard.load_training_data()
            if training_data.empty:
                return {}
                
            # Load model
            model = load_model()
            if model is None:
                return {}
                
            # Calculate performance metrics (simplified)
            return {
                'training_samples': len(training_data),
                'feature_count': len(training_data.columns) - 1,
                'model_type': 'Random Forest',
                'model_size_mb': 118,  # From file size
                'plan_types': training_data['Workout_Plan'].unique().tolist() if 'Workout_Plan' in training_data.columns else []
            }
        except Exception as e:
            return {'error': str(e)}
def get_admin_css():
    """Returns the definitive CSS for the admin dashboard layout and styling."""
    return """
    <style>
    /* === DEFINITIVE GLOBAL LAYOUT FIX V3 (ADMIN) === */

    /* --- 1. Core App Structure (Flexbox) --- */
    .stApp {
        display: flex !important;
        flex-direction: row !important;
        align-items: flex-start !important; /* CRITICAL: Prevents vertical stretching */
        min-height: 100vh !important;
        overflow-x: hidden !important;
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%) !important;
    }

    /* --- 2. Sidebar --- */
    section[data-testid="stSidebar"][aria-expanded="true"] {
        width: 280px !important;
        min-width: 280px !important;
        max-width: 280px !important;
        flex-shrink: 0 !important;
        height: 100vh !important;
        overflow-y: auto !important;
        position: relative !important;
        background: linear-gradient(180deg, #2d3748 0%, #1a202c 100%) !important;
        border-right: 2px solid rgba(78, 205, 196, 0.3) !important;
        z-index: 100;
    }

    /* --- 3. Main Content Area --- */
    .main {
        flex-grow: 1 !important;
        width: calc(100% - 280px) !important;
        max-width: calc(100% - 280px) !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        padding: 0 !important;
    }

    .main .block-container {
        padding: 2rem !important;
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }

    /* --- 4. Global Failsafe (The Final Word on Overflow) --- */
    .main * {
        max-width: 100% !important;
        box-sizing: border-box !important;
        word-wrap: break-word !important;
    }

    /* --- 5. Specific Component Fixes --- */
    div[data-testid="stDataFrame"], .ag-theme-streamlit {
        width: 100% !important;
        max-width: calc(100vw - 320px) !important;
        overflow-x: auto !important;
        box-sizing: border-box !important;
    }
    
    /* Additional dataframe container fix */
    div[data-testid="stDataFrame"] > div {
        width: 100% !important;
        overflow-x: auto !important;
    }
    
    /* ULTIMATE OVERFLOW PREVENTION - ALL STREAMLIT COMPONENTS */
    div[data-testid="stDataFrame"],
    div[data-testid="stTable"],
    div[data-testid="stMetric"],
    div[data-testid="stPlotlyChart"],
    div[data-testid="stVegaLiteChart"],
    .stDataFrame,
    .stTable,
    .dataframe {
        width: 100% !important;
        max-width: 100% !important;
        overflow-x: auto !important;
        box-sizing: border-box !important;
    }

    /* --- 6. Responsive Design --- */
    @media (max-width: 768px) {
        .main { width: 100% !important; max-width: 100% !important; }
        .main .block-container { padding: 1rem !important; }
        section[data-testid="stSidebar"][aria-expanded="false"] + .main {
             width: 100% !important; max-width: 100% !important;
        }
    }

    /* --- App-Specific Styling (Headers, Grids, etc.) --- */
    .admin-page-header { text-align: center; margin-bottom: 2rem; padding: 2rem 1.5rem; background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%); border-radius: 20px; box-shadow: 0 8px 32px rgba(0,0,0,0.3); }
    .admin-page-header h1 { font-size: 2rem; font-weight: 800; color: white; margin-bottom: 0.5rem; }
    .admin-page-header p { font-size: 1.1rem; color: rgba(255, 255, 255, 0.9); margin: 0; }
    .admin-section-header { margin-top: 2rem; margin-bottom: 1.5rem; padding-bottom: 0.5rem; border-bottom: 2px solid rgba(59, 130, 246, 0.3); }
    .admin-section-header h2 { font-size: 1.5rem; color: white; font-weight: 700; }
    .admin-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 1.5rem; }
    .admin-metrics-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1.5rem; margin-bottom: 2rem; }
    .admin-chart-container { background: rgba(30, 41, 59, 0.9); border: 1px solid rgba(59, 130, 246, 0.2); border-radius: 16px; padding: 1.5rem; box-shadow: 0 8px 24px rgba(0,0,0,0.2); height: 100%; }
    .admin-chart-container h3 { text-align: center; margin-top: 0; margin-bottom: 1.5rem; color: #3b82f6; font-size: 1.2rem; }
    .stMetric { background: rgba(30, 41, 59, 0.9); border: 1px solid rgba(59, 130, 246, 0.2); border-radius: 16px; padding: 1.5rem; }
    </style>
    """

def create_dashboard_ui():
    """Main dashboard UI"""
    st.set_page_config(
        page_title="FlexIT Admin Dashboard", 
        page_icon="", 
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Inject the definitive admin CSS
    st.markdown(get_admin_css(), unsafe_allow_html=True)

def main():
    """Main function to run the dashboard"""
    
    if not check_admin_session():
        show_admin_login()
        return

    # Initialize dashboard and analytics
    dashboard = FlexITAdminDashboard()
    analytics = DashboardAnalytics(dashboard)
    
    # Load data
    users_df, workout_plans_df, completions_df, feedback_df = dashboard.load_data()
    training_data = dashboard.load_training_data()
    exercise_data = dashboard.load_exercise_data()
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <h2> Dashboard Navigation</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="sidebar-nav">', unsafe_allow_html=True)
        
        page = st.selectbox(
            "Select Dashboard Section",
            [
                "User Management",
                "User Analytics", 
                "AI/ML Performance", 
                "Workout Analytics", 
                "Feedback Intelligence", 
                "Nutrition Analytics", 
                "Business Intelligence", 
                "Advanced Analytics", 
                "Real-time Monitoring", 
                "System Administration"
            ]
        )
        
        st.markdown('</div>', unsafe_allow_html=True)

    # Main content area
    create_dashboard_ui()
    
    # Admin header
    show_admin_header()
    show_change_password_modal()
    
    # Main header
    st.markdown("""
    <div class="main-header">
        <h1><img src="https://flexit-ai.netlify.app/logo.png" width="50"> FlexIT Admin Dashboard</h1>
        <p>AI-Powered Fitness Analytics & Business Intelligence Platform</p>
    </div>
    """, unsafe_allow_html=True)

    # Page routing
    if page == "User Management":
        show_user_management_page()
    elif page == "User Analytics":
        show_user_analytics_page(analytics, users_df)
    elif page == "AI/ML Performance":
        show_ml_performance_page(analytics, training_data)
    elif page == "Workout Analytics":
        show_workout_analytics_page(analytics, workout_plans_df, completions_df, exercise_data)
    elif page == "Feedback Intelligence":
        show_feedback_intelligence_page(analytics, feedback_df)
    elif page == "Nutrition Analytics":
        show_nutrition_analytics_page()
    elif page == "Business Intelligence":
        show_business_intelligence_page(users_df, workout_plans_df, completions_df)
    elif page == "Advanced Analytics":
        show_advanced_analytics_page(users_df, workout_plans_df, training_data)
    elif page == "Real-time Monitoring":
        show_realtime_monitoring_page(dashboard)
    elif page == "System Administration":
        show_system_admin_page(dashboard)

if __name__ == "__main__":
    main()
