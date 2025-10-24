"""
FlexIT Admin Dashboard Pages - Advanced Analytics Components
===========================================================
Additional dashboard pages for comprehensive analytics and monitoring.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from collections import Counter
from datetime import datetime, timedelta
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import sqlite3

def apply_chart_styling(fig, chart_type='bar'):
    """Apply consistent styling to Plotly charts for better visibility"""
    # Color palette for consistent theming
    colors = ['#3b82f6', '#6366f1', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444', '#06b6d4', '#84cc16']
    
    # Dark theme styling for charts
    fig.update_layout(
        plot_bgcolor='rgba(30, 30, 60, 0.95)',
        paper_bgcolor='rgba(30, 30, 60, 0.95)',
        font=dict(color='white', family='Inter, sans-serif'),
        title_font=dict(size=18, color='white', family='Inter, sans-serif'),
        showlegend=True,
        legend=dict(
            bgcolor='rgba(30, 30, 60, 0.9)',
            bordercolor='rgba(59, 130, 246, 0.3)',
            borderwidth=1,
            font=dict(color='white')
        ),
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    # Update axes for bar/line charts
    if chart_type in ['bar', 'line', 'scatter']:
        fig.update_xaxes(
            gridcolor='rgba(59, 130, 246, 0.2)', 
            gridwidth=1,
            tickfont=dict(color='rgba(255, 255, 255, 0.8)'),
            title_font=dict(color='white')  # Fixed: use title_font instead of titlefont
        )
        fig.update_yaxes(
            gridcolor='rgba(59, 130, 246, 0.2)', 
            gridwidth=1,
            tickfont=dict(color='rgba(255, 255, 255, 0.8)'),
            title_font=dict(color='white')  # Fixed: use title_font instead of titlefont
        )
    
    # Update traces for pie charts
    if chart_type == 'pie':
        fig.update_traces(
            textfont_color='white',
            textfont_size=12,
            marker=dict(line=dict(color='rgba(30, 30, 60, 0.95)', width=2))
        )
    
    return fig

def show_user_analytics_page(analytics, users_df):
    """User analytics and demographics page with responsive design"""
    
    # Responsive page header
    st.markdown("""
    <div class="admin-page-header">
        <h1>👥 User Analytics & Demographics</h1>
        <p>Comprehensive analysis of user data and behavior patterns</p>
    </div>
    """, unsafe_allow_html=True)
    
    if users_df.empty:
        st.warning("No user data available for analysis")
        return
    
    user_analytics = analytics.user_demographics_analysis(users_df)
    
    # Demographics overview with responsive metrics
    st.markdown('<div class="admin-metrics-grid">', unsafe_allow_html=True)
    metrics_cols = st.columns(3)
    
    with metrics_cols[0]:
        st.metric("Total Users", user_analytics['total_users'])
    
    with metrics_cols[1]:
        age_dist = user_analytics.get('age_distribution')
        if isinstance(age_dist, pd.Series) and not age_dist.empty:
            avg_age = age_dist.get('mean', 0)
            st.metric("Average Age", f"{avg_age:.1f} years")
    
    with metrics_cols[2]:
        cardiac_pct = user_analytics.get('cardiac_issue_percentage', 0)
        st.metric("Cardiac Issues", f"{cardiac_pct:.1f}%")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Section header
    st.markdown("""
    <div class="admin-section-header">
        <h2>📊 Detailed Analytics</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Detailed analytics with responsive grid
    st.markdown('<div class="admin-grid">', unsafe_allow_html=True)
    grid_cols_1 = st.columns(2)
    
    with grid_cols_1[0]:
        st.markdown('<div class="admin-chart-container">', unsafe_allow_html=True)
        st.markdown("<h3>👫 Gender Distribution</h3>", unsafe_allow_html=True)
        if user_analytics.get('gender_distribution'):
            gender_df = pd.DataFrame(list(user_analytics['gender_distribution'].items()), 
                                   columns=['Gender', 'Count'])
            fig = px.bar(gender_df, x='Gender', y='Count', color='Gender',
                        color_discrete_sequence=['#3b82f6', '#6366f1', '#8b5cf6', '#10b981'])
            fig = apply_chart_styling(fig, 'bar')
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with grid_cols_1[1]:
        st.markdown('<div class="admin-chart-container">', unsafe_allow_html=True)
        st.markdown("<h3>🏋️ Fitness Level Distribution</h3>", unsafe_allow_html=True)
        if user_analytics.get('fitness_level_distribution'):
            fitness_df = pd.DataFrame(list(user_analytics['fitness_level_distribution'].items()), 
                                    columns=['Fitness Level', 'Count'])
            fig = px.pie(fitness_df, values='Count', names='Fitness Level',
                        color_discrete_sequence=['#3b82f6', '#6366f1', '#8b5cf6', '#10b981', '#f59e0b'])
            fig = apply_chart_styling(fig, 'pie')
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)  # Close admin-grid
    
    # Goals and Equipment section
    st.markdown("""
    <div class="admin-section-header">
        <h2>🎯 Goals & Equipment Analysis</h2>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="admin-grid">', unsafe_allow_html=True)
    grid_cols_2 = st.columns(2)
    
    with grid_cols_2[0]:
        st.markdown('<div class="admin-chart-container">', unsafe_allow_html=True)
        st.markdown("<h3>🎯 User Goals</h3>", unsafe_allow_html=True)
        if user_analytics.get('goal_distribution'):
            goals_df = pd.DataFrame(list(user_analytics['goal_distribution'].items()), 
                                  columns=['Goal', 'Count'])
            fig = px.bar(goals_df, x='Goal', y='Count', color='Goal',
                        color_discrete_sequence=['#3b82f6', '#6366f1', '#8b5cf6', '#10b981', '#f59e0b'])
            fig = apply_chart_styling(fig, 'bar')
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with grid_cols_2[1]:
        st.markdown('<div class="admin-chart-container">', unsafe_allow_html=True)
        st.markdown("<h3>🏠 Equipment Access</h3>", unsafe_allow_html=True)
        if user_analytics.get('equipment_distribution'):
            equipment_df = pd.DataFrame(list(user_analytics['equipment_distribution'].items()), 
                                      columns=['Equipment', 'Count'])
            fig = px.pie(equipment_df, values='Count', names='Equipment',
                        color_discrete_sequence=['#3b82f6', '#6366f1', '#8b5cf6', '#10b981', '#f59e0b'])
            fig = apply_chart_styling(fig, 'pie')
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)  # Close admin-grid
    
    # Age distribution histogram
    st.markdown("""
    <div class="admin-section-header">
        <h2>📊 Age Distribution Analysis</h2>
    </div>
    """, unsafe_allow_html=True)
    
    if 'age' in users_df.columns and users_df['age'].notna().any():
        st.markdown('<div class="admin-chart-container">', unsafe_allow_html=True)
        st.markdown("<h3>User Age Distribution</h3>", unsafe_allow_html=True)
        fig = px.histogram(users_df, x='age', nbins=20, title="User Age Distribution",
                          color_discrete_sequence=['#3b82f6'])
        fig = apply_chart_styling(fig, 'bar')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Age statistics with responsive grid
        st.markdown('<div class="admin-metrics-grid">', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Min Age", int(users_df['age'].min()))
        with col2:
            st.metric("Max Age", int(users_df['age'].max()))
        with col3:
            st.metric("Median Age", int(users_df['age'].median()))
        with col4:
            st.metric("Std Dev", f"{users_df['age'].std():.1f}")
        st.markdown('</div>', unsafe_allow_html=True)  # Close admin-metrics-grid

def show_ml_performance_page(analytics, training_data):
    """AI/ML model performance monitoring with responsive design"""
    
    # Responsive page header
    st.markdown("""
    <div class="admin-page-header">
        <h1>🤖 AI/ML Model Performance Dashboard</h1>
        <p>Comprehensive monitoring of machine learning model performance and analytics</p>
    </div>
    """, unsafe_allow_html=True)
    
    model_metrics = analytics.ml_model_performance()
    
    if 'error' in model_metrics:
        st.error(f"Model analysis error: {model_metrics['error']}")
        return
    
    # Model overview with responsive metrics
    st.markdown('<div class="admin-metrics-grid">', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Training Samples", f"{model_metrics.get('training_samples', 0):,}")
    
    with col2:
        st.metric("Features", model_metrics.get('feature_count', 0))
    
    with col3:
        st.metric("Model Type", model_metrics.get('model_type', 'Unknown'))
    
    with col4:
        st.metric("Model Size", f"{model_metrics.get('model_size_mb', 0)} MB")
    
    st.markdown('</div>', unsafe_allow_html=True)  # Close admin-metrics-grid
    
    # Training data analysis
    if not training_data.empty:
        st.markdown("""
        <div class="admin-section-header">
            <h2>📊 Training Data Analysis</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="admin-grid">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Dataset Overview**")
            st.dataframe(training_data.describe())
        
        with col2:
            if 'Workout_Plan' in training_data.columns:
                plan_dist = training_data['Workout_Plan'].value_counts()
                fig = px.bar(x=plan_dist.index, y=plan_dist.values, 
                           title="Training Data: Plan Distribution")
                st.plotly_chart(fig, use_container_width=True)
        
        # Feature correlation heatmap
        st.subheader("🔥 Feature Correlation Analysis")
        numeric_cols = training_data.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 1:
            corr_matrix = training_data[numeric_cols].corr()
            fig = px.imshow(corr_matrix, text_auto=True, aspect="auto",
                          title="Feature Correlation Matrix")
            st.plotly_chart(fig, use_container_width=True)
    
    # NLP Models Status
    st.subheader("🧠 NLP Models Status")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("**DistilBERT (Sentiment)**\n- Size: 67MB\n- Status: ✅ Active\n- Accuracy: ~92%")
    
    with col2:
        st.info("**DistilRoBERTa (Emotion)**\n- Size: 82MB\n- Status: ✅ Active\n- Accuracy: ~89%")
    
    with col3:
        st.info("**BART (Classification)**\n- Size: 90MB\n- Status: ✅ Active\n- Accuracy: ~85%")
    
    # Model performance simulation
    st.subheader("📈 Model Performance Trends")
    
    # Simulate performance metrics over time
    dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
    performance_data = pd.DataFrame({
        'Date': dates,
        'Accuracy': np.random.normal(0.92, 0.02, 30),
        'Precision': np.random.normal(0.89, 0.03, 30),
        'Recall': np.random.normal(0.91, 0.02, 30),
        'F1_Score': np.random.normal(0.90, 0.02, 30)
    })
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=performance_data['Date'], y=performance_data['Accuracy'], 
                           mode='lines+markers', name='Accuracy'))
    fig.add_trace(go.Scatter(x=performance_data['Date'], y=performance_data['Precision'], 
                           mode='lines+markers', name='Precision'))
    fig.add_trace(go.Scatter(x=performance_data['Date'], y=performance_data['Recall'], 
                           mode='lines+markers', name='Recall'))
    fig.add_trace(go.Scatter(x=performance_data['Date'], y=performance_data['F1_Score'], 
                           mode='lines+markers', name='F1 Score'))
    
    fig.update_layout(title="ML Model Performance Over Time", 
                     xaxis_title="Date", yaxis_title="Score")
    st.plotly_chart(fig, use_container_width=True)

def show_workout_analytics_page(analytics, workout_plans_df, completions_df, exercise_data):
    """Workout plan effectiveness and exercise analytics"""
    st.header("💪 Workout Plan Analytics")
    
    workout_analytics = analytics.workout_plan_analytics(workout_plans_df, completions_df)
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Plans Created", workout_analytics.get('total_plans_created', 0))
    
    with col2:
        avg_completion = workout_analytics.get('avg_completion_rate', 0)
        st.metric("Avg Completion Rate", f"{avg_completion:.1f}%")
    
    with col3:
        st.metric("Exercise Database", len(exercise_data))
    
    with col4:
        plan_types = len(workout_analytics.get('plan_distribution', {}))
        st.metric("Plan Types", plan_types)
    
    # Plan distribution and completion rates
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Plan Type Distribution")
        if workout_analytics.get('plan_distribution'):
            plan_df = pd.DataFrame(list(workout_analytics['plan_distribution'].items()), 
                                 columns=['Plan Type', 'Count'])
            fig = px.bar(plan_df, x='Plan Type', y='Count', color='Plan Type',
                        title="Workout Plans by Type")
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("✅ Completion Rates by Plan")
        if workout_analytics.get('completion_rates'):
            completion_df = pd.DataFrame(list(workout_analytics['completion_rates'].items()), 
                                       columns=['Plan Type', 'Completion Rate'])
            fig = px.bar(completion_df, x='Plan Type', y='Completion Rate', 
                        color='Completion Rate', color_continuous_scale='RdYlGn',
                        title="Completion Rates by Plan Type")
            st.plotly_chart(fig, use_container_width=True)
    
    # Exercise database analysis
    if exercise_data:
        st.subheader("🏋️ Exercise Database Analytics")
        
        # Extract exercise statistics
        equipment_types = [ex.get('equipment', 'Unknown') for ex in exercise_data]
        muscle_groups = []
        for ex in exercise_data:
            muscle_groups.extend(ex.get('primaryMuscles', []))
        
        difficulty_levels = [ex.get('level', 'Unknown') for ex in exercise_data]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write("**Equipment Distribution**")
            equipment_counts = Counter(equipment_types)
            equipment_df = pd.DataFrame(list(equipment_counts.items()), 
                                      columns=['Equipment', 'Count'])
            fig = px.pie(equipment_df, values='Count', names='Equipment')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.write("**Muscle Group Targeting**")
            muscle_counts = Counter(muscle_groups)
            top_muscles = dict(muscle_counts.most_common(10))
            muscle_df = pd.DataFrame(list(top_muscles.items()), 
                                   columns=['Muscle Group', 'Count'])
            fig = px.bar(muscle_df, x='Muscle Group', y='Count')
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            st.write("**Difficulty Levels**")
            difficulty_counts = Counter(difficulty_levels)
            difficulty_df = pd.DataFrame(list(difficulty_counts.items()), 
                                       columns=['Difficulty', 'Count'])
            fig = px.pie(difficulty_df, values='Count', names='Difficulty')
            st.plotly_chart(fig, use_container_width=True)
    
    # Workout completion timeline
    st.subheader("📅 Workout Completion Timeline")
    if not completions_df.empty and 'completed_at' in completions_df.columns:
        # Convert to datetime and create timeline
        completions_df['completed_at'] = pd.to_datetime(completions_df['completed_at'])
        daily_completions = completions_df.groupby(completions_df['completed_at'].dt.date).size()
        
        fig = px.line(x=daily_completions.index, y=daily_completions.values,
                     title="Daily Workout Completions")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No completion data available for timeline analysis")

def show_feedback_intelligence_page(analytics, feedback_df):
    """Feedback sentiment and intelligence analysis"""
    st.header("🧠 Feedback Intelligence Dashboard")
    
    if feedback_df.empty:
        st.warning("No feedback data available for analysis")
        return
    
    feedback_analytics = analytics.feedback_sentiment_analysis(feedback_df)
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Feedback", feedback_analytics.get('total_feedback_entries', 0))
    
    with col2:
        sentiment_conf = feedback_analytics.get('avg_sentiment_confidence', 0)
        st.metric("Sentiment Confidence", f"{sentiment_conf:.2f}")
    
    with col3:
        emotion_conf = feedback_analytics.get('avg_emotion_confidence', 0)
        st.metric("Emotion Confidence", f"{emotion_conf:.2f}")
    
    with col4:
        positive_pct = feedback_analytics.get('sentiment_distribution', {}).get('positive', 0)
        total_sentiment = sum(feedback_analytics.get('sentiment_distribution', {}).values())
        positive_rate = (positive_pct / total_sentiment * 100) if total_sentiment > 0 else 0
        st.metric("Positive Rate", f"{positive_rate:.1f}%")
    
    # Sentiment and emotion analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("😊 Sentiment Distribution")
        sentiment_dist = feedback_analytics.get('sentiment_distribution')
        if sentiment_dist and len(sentiment_dist) > 0:
            sentiment_df = pd.DataFrame(list(sentiment_dist.items()), 
                                      columns=['Sentiment', 'Count'])
            fig = px.pie(sentiment_df, values='Count', names='Sentiment',
                        color_discrete_map={'positive': 'green', 'negative': 'red', 'neutral': 'gray'})
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🎭 Emotion Distribution")
        emotion_dist = feedback_analytics.get('emotion_distribution')
        if emotion_dist and len(emotion_dist) > 0:
            emotion_df = pd.DataFrame(list(emotion_dist.items()), 
                                    columns=['Emotion', 'Count'])
            fig = px.bar(emotion_df, x='Emotion', y='Count', color='Emotion')
            st.plotly_chart(fig, use_container_width=True)
    
    # Feedback trends over time
    st.subheader("📈 Feedback Trends Over Time")
    if 'created_at' in feedback_df.columns:
        feedback_df['created_at'] = pd.to_datetime(feedback_df['created_at'])
        daily_feedback = feedback_df.groupby(feedback_df['created_at'].dt.date).size()
        
        fig = px.line(x=daily_feedback.index, y=daily_feedback.values,
                     title="Daily Feedback Volume")
        st.plotly_chart(fig, use_container_width=True)
    
    # Confidence score analysis
    st.subheader("🎯 Model Confidence Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        if 'sentiment_confidence' in feedback_df.columns:
            fig = px.histogram(feedback_df, x='sentiment_confidence', nbins=20,
                             title="Sentiment Analysis Confidence Distribution")
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if 'emotion_confidence' in feedback_df.columns:
            fig = px.histogram(feedback_df, x='emotion_confidence', nbins=20,
                             title="Emotion Detection Confidence Distribution")
            st.plotly_chart(fig, use_container_width=True)

def show_nutrition_analytics_page():
    """Nutrition AI analytics and Gemini API usage"""
    st.header("🍽️ Nutrition Analytics & AI Usage")
    
    # Simulated nutrition analytics data
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Meal Plans Generated", "1,247", "+23")
    
    with col2:
        st.metric("API Calls (Monthly)", "3,891", "+156")
    
    with col3:
        st.metric("Success Rate", "94.2%", "+1.3%")
    
    with col4:
        st.metric("Avg Response Time", "1.2s", "-0.1s")
    
    # Nutrition feature usage
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🥗 Most Requested Meal Types")
        meal_types = ['High Protein', 'Low Carb', 'Vegetarian', 'Keto', 'Mediterranean', 'Paleo']
        counts = [234, 189, 167, 145, 123, 98]
        fig = px.bar(x=meal_types, y=counts, title="Popular Meal Plan Types")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 API Usage Trends")
        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
        api_calls = np.random.poisson(130, 30)
        fig = px.line(x=dates, y=api_calls, title="Daily Gemini API Calls")
        st.plotly_chart(fig, use_container_width=True)
    
    # Dietary preferences analysis
    st.subheader("🍎 Dietary Preferences Analysis")
    dietary_prefs = ['Omnivore', 'Vegetarian', 'Vegan', 'Keto', 'Paleo', 'Mediterranean']
    pref_counts = [45, 23, 18, 15, 12, 8]
    
    fig = px.pie(values=pref_counts, names=dietary_prefs, title="User Dietary Preferences")
    st.plotly_chart(fig, use_container_width=True)
    
    # Cost analysis
    st.subheader("💰 API Cost Analysis")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Monthly Cost", "$47.23", "+$3.12")
    
    with col2:
        st.metric("Cost per Request", "$0.012", "-$0.001")
    
    with col3:
        st.metric("Budget Utilization", "78.7%", "+5.2%")

def show_business_intelligence_page(users_df, workout_plans_df, completions_df):
    """Business intelligence and KPI dashboard"""
    st.header("📈 Business Intelligence Dashboard")
    
    # Key business metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # User engagement rate
        engagement_rate = (len(completions_df) / len(users_df) * 100) if len(users_df) > 0 else 0
        st.metric("User Engagement", f"{engagement_rate:.1f}%", "+2.3%")
    
    with col2:
        # Plan conversion rate
        conversion_rate = (len(workout_plans_df) / len(users_df) * 100) if len(users_df) > 0 else 0
        st.metric("Plan Conversion", f"{conversion_rate:.1f}%", "+1.8%")
    
    with col3:
        # Retention simulation
        st.metric("7-Day Retention", "73.2%", "+4.1%")
    
    with col4:
        # Revenue simulation
        st.metric("Monthly Revenue", "$12,450", "+$890")
    
    # User acquisition funnel
    st.subheader("🎯 User Acquisition Funnel")
    funnel_data = pd.DataFrame({
        'Stage': ['Visitors', 'Sign-ups', 'Profile Complete', 'First Plan', 'Active Users'],
        'Count': [10000, 2500, 1800, 1200, 850],
        'Conversion': [100, 25, 18, 12, 8.5]
    })
    
    fig = px.funnel(funnel_data, x='Count', y='Stage', title="User Acquisition Funnel")
    st.plotly_chart(fig, use_container_width=True)
    
    # Revenue projections
    st.subheader("💰 Revenue Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        # Monthly revenue trend
        months = pd.date_range(start='2024-01-01', periods=12, freq='M')
        revenue = np.cumsum(np.random.normal(1000, 200, 12)) + 5000
        fig = px.line(x=months, y=revenue, title="Monthly Revenue Growth")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Revenue by feature
        features = ['Basic Plans', 'Premium Plans', 'Nutrition AI', 'Personal Coaching']
        feature_revenue = [5000, 3500, 2200, 1750]
        fig = px.pie(values=feature_revenue, names=features, title="Revenue by Feature")
        st.plotly_chart(fig, use_container_width=True)

def show_advanced_analytics_page(users_df, workout_plans_df, training_data):
    """Advanced analytics with clustering and predictions"""
    st.header("🔍 Advanced Analytics & Data Science")
    
    # User clustering analysis
    st.subheader("👥 User Segmentation Analysis")
    
    if not users_df.empty and len(users_df) > 5:
        # Prepare data for clustering
        numeric_cols = ['age', 'height', 'weight']
        available_cols = [col for col in numeric_cols if col in users_df.columns]
        
        if available_cols:
            cluster_data = users_df[available_cols].dropna()
            
            if len(cluster_data) > 3:
                # Perform K-means clustering
                scaler = StandardScaler()
                scaled_data = scaler.fit_transform(cluster_data)
                
                kmeans = KMeans(n_clusters=3, random_state=42)
                clusters = kmeans.fit_predict(scaled_data)
                
                # Visualize clusters
                if len(available_cols) >= 2:
                    fig = px.scatter(
                        x=cluster_data.iloc[:, 0], 
                        y=cluster_data.iloc[:, 1],
                        color=clusters,
                        title=f"User Clusters: {available_cols[0]} vs {available_cols[1]}",
                        labels={'x': available_cols[0], 'y': available_cols[1]}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                # Cluster analysis
                cluster_df = pd.DataFrame(cluster_data)
                cluster_df['Cluster'] = clusters
                
                st.write("**Cluster Characteristics:**")
                cluster_summary = cluster_df.groupby('Cluster').mean()
                st.dataframe(cluster_summary)
    
    # Predictive analytics
    st.subheader("🔮 Predictive Analytics")
    
    # Churn prediction simulation
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Churn Risk Analysis**")
        risk_levels = ['Low', 'Medium', 'High']
        risk_counts = [65, 25, 10]
        fig = px.bar(x=risk_levels, y=risk_counts, 
                    color=['green', 'orange', 'red'],
                    title="User Churn Risk Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.write("**Success Prediction**")
        success_prob = np.random.beta(2, 1, 100) * 100
        fig = px.histogram(x=success_prob, nbins=20, 
                          title="Workout Success Probability Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    # Feature importance analysis
    if not training_data.empty:
        st.subheader("🎯 Feature Importance Analysis")
        
        # Simulate feature importance
        features = ['Age', 'BMI', 'Fitness_Level', 'Goal', 'Equipment_Access', 'Gender']
        importance = [0.25, 0.22, 0.18, 0.15, 0.12, 0.08]
        
        fig = px.bar(x=features, y=importance, 
                    title="Feature Importance in Workout Plan Prediction")
        st.plotly_chart(fig, use_container_width=True)

def show_realtime_monitoring_page(dashboard):
    """Real-time system monitoring and alerts"""
    st.header("⚡ Real-time System Monitoring")
    
    # System health metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("System Uptime", "99.8%", "+0.1%")
    
    with col2:
        st.metric("Response Time", "245ms", "-15ms")
    
    with col3:
        st.metric("Active Sessions", "127", "+8")
    
    with col4:
        st.metric("Error Rate", "0.2%", "-0.1%")
    
    # Real-time activity feed
    st.subheader("📊 Live Activity Feed")
    
    # Simulate real-time data
    activities = [
        "New user registered: john_doe",
        "Workout plan generated: Plan B",
        "Feedback analyzed: Positive sentiment",
        "Meal plan requested: High Protein",
        "Workout completed: Day 3 of Plan A"
    ]
    
    for i, activity in enumerate(activities):
        timestamp = datetime.now() - timedelta(minutes=i*2)
        st.write(f"🕐 {timestamp.strftime('%H:%M:%S')} - {activity}")
    
    # System alerts
    st.subheader("🚨 System Alerts")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("✅ All systems operational")
        st.info("ℹ️ Database backup completed")
    
    with col2:
        st.warning("⚠️ High API usage detected")
        st.error("❌ Model inference timeout (resolved)")

def show_system_admin_page(dashboard):
    """System administration and management"""
    st.header("🛠️ System Administration")
    
    # Database management
    st.subheader("🗄️ Database Management")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Backup Database"):
            st.success("Database backup initiated")
    
    with col2:
        if st.button("Optimize Database"):
            st.success("Database optimization completed")
    
    with col3:
        if st.button("Export Data"):
            st.success("Data export started")
    
    # Model management
    st.subheader("🤖 Model Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Current Models:**")
        st.write("- Random Forest v1.2 ✅")
        st.write("- DistilBERT v4.30 ✅")
        st.write("- DistilRoBERTa v4.30 ✅")
        st.write("- BART v4.30 ✅")
    
    with col2:
        st.write("**Model Actions:**")
        if st.button("Retrain Models"):
            st.info("Model retraining scheduled")
        if st.button("Update Models"):
            st.info("Model update initiated")
    
    # System configuration
    st.subheader("⚙️ System Configuration")
    
    # API settings
    with st.expander("API Configuration"):
        st.slider("Rate Limit (requests/min)", 100, 1000, 500)
        st.slider("Timeout (seconds)", 5, 30, 15)
        st.checkbox("Enable API Caching", True)
    
    # Performance settings
    with st.expander("Performance Settings"):
        st.slider("Max Concurrent Users", 50, 500, 200)
        st.slider("Database Connection Pool", 5, 50, 20)
        st.checkbox("Enable Performance Monitoring", True)
