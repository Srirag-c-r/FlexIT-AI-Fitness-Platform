import sqlite3
import hashlib
import os
import streamlit as st
import json
from datetime import datetime, timedelta

# Initialize database
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        height REAL,
        weight REAL,
        fitness_level TEXT,
        goal TEXT,
        diet TEXT,
        cardiac_issue BOOLEAN,
        equipment TEXT
    )
    ''')
    c.execute('''
    CREATE TABLE IF NOT EXISTS workout_plans (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL,
        plan TEXT NOT NULL,
        schedule TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    c.execute('''
    CREATE TABLE IF NOT EXISTS workout_completions (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL,
        workout_plan_id INTEGER NOT NULL,
        day_name TEXT NOT NULL,
        completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (workout_plan_id) REFERENCES workout_plans (id)
    )
    ''')
    c.execute('''
    CREATE TABLE IF NOT EXISTS feedback_analysis (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL,
        workout_plan_id INTEGER NOT NULL,
        feedback_text TEXT NOT NULL,
        sentiment_label TEXT,
        sentiment_confidence REAL,
        emotion_label TEXT,
        emotion_confidence REAL,
        aspects TEXT,
        recommendations TEXT,
        confidence_score REAL,
        analysis_result TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (workout_plan_id) REFERENCES workout_plans (id)
    )
    ''')
    conn.commit()
    conn.close()

# Hash password
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Register new user
def register_user(username, email, password):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Check if username or email already exists
        c.execute("SELECT * FROM users WHERE username = ? OR email = ?", (username, email))
        if c.fetchone() is not None:
            conn.close()
            return False, "Username or email already exists"
        
        # Hash the password before storing
        hashed_password = hash_password(password)
        
        # Insert new user
        c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", 
                 (username, email, hashed_password))
        conn.commit()
        conn.close()
        return True, "Registration successful"
    except Exception as e:
        return False, f"Registration error: {str(e)}"

# Login user
def login_user(username, password):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Get user by username
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = c.fetchone()
        conn.close()
        
        if user is None:
            return False, "Invalid username or password"
        
        # Check password
        hashed_password = hash_password(password)
        if hashed_password != user[3]:  # Index 3 is the password field
            return False, "Invalid username or password"
        
        return True, user
    except Exception as e:
        return False, f"Login error: {str(e)}"

# Update user profile
def update_user_profile(username, age, gender, height, weight, fitness_level, goal, diet, cardiac_issue, equipment):
    """Updates the user's profile information in the database."""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('''
            UPDATE users
            SET age = ?, gender = ?, height = ?, weight = ?, fitness_level = ?,
                goal = ?, diet = ?, cardiac_issue = ?, equipment = ?
            WHERE username = ?
        ''', (age, gender, height, weight, fitness_level, goal, diet, cardiac_issue, equipment, username))
        conn.commit()
        conn.close()
        return True, "Profile updated successfully"
    except sqlite3.Error as e:
        print(f"Database error: {e}") # It's good practice to log the error
        return False, f"Update error: {str(e)}"

# Get user profile
def get_user_profile(username):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = c.fetchone()
        conn.close()
        
        if user is None:
            return None
        
        # Convert to dictionary
        columns = ['id', 'username', 'email', 'password', 'age', 'gender', 'height', 'weight', 
                  'fitness_level', 'goal', 'diet', 'cardiac_issue', 'equipment']
        user_dict = {columns[i]: user[i] for i in range(len(columns)) if i != 3}  # Skip password
        
        return user_dict
    except Exception as e:
        print(f"Error getting user profile: {str(e)}")
        return None


def save_workout_plan(user_id, plan, schedule):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Debug: Print what we're trying to save
        print(f"DEBUG: Saving workout plan - user_id: {user_id}, plan: {plan}")
        print(f"DEBUG: Schedule type: {type(schedule)}, length: {len(schedule) if isinstance(schedule, dict) else 'N/A'}")
        
        # Save new workout plan without deleting previous ones
        schedule_json = json.dumps(schedule)
        print(f"DEBUG: Schedule JSON length: {len(schedule_json)}")
        
        c.execute("INSERT INTO workout_plans (user_id, plan, schedule) VALUES (?, ?, ?)",
                  (user_id, plan, schedule_json))
        workout_plan_id = c.lastrowid
        conn.commit()
        conn.close()
        
        print(f"DEBUG: Successfully saved workout plan with ID: {workout_plan_id}")
        return workout_plan_id
    except Exception as e:
        print(f"Error saving workout plan: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return None

def get_workout_plan(user_id):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        # Return the latest plan including its ID so callers can persist it
        c.execute("SELECT id, plan, schedule, created_at FROM workout_plans WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", (user_id,))
        plan_data = c.fetchone()
        conn.close()
        if plan_data:
            print(f"DEBUG: Retrieved workout plan - ID: {plan_data[0]}, Plan: {plan_data[1]}, Created: {plan_data[3]}")
            return {'id': plan_data[0], 'plan': plan_data[1], 'schedule': json.loads(plan_data[2]), 'created_at': plan_data[3]}
        return None
    except Exception as e:
        print(f"Error getting workout plan: {e}")
        return None

def get_workout_plan_by_id(user_id, plan_id):
    """Get a specific workout plan by its ID"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT id, plan, schedule, created_at FROM workout_plans WHERE user_id = ? AND id = ?", (user_id, plan_id))
        plan_data = c.fetchone()
        conn.close()
        if plan_data:
            print(f"DEBUG: Retrieved specific workout plan - ID: {plan_data[0]}, Plan: {plan_data[1]}, Created: {plan_data[3]}")
            return {'id': plan_data[0], 'plan': plan_data[1], 'schedule': json.loads(plan_data[2]), 'created_at': plan_data[3]}
        else:
            print(f"DEBUG: No workout plan found for user_id: {user_id}, plan_id: {plan_id}")
        return None
    except Exception as e:
        print(f"Error getting workout plan by ID: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return None

def is_profile_complete(user_id):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('''
        SELECT age, gender, height, weight, fitness_level, goal, diet, cardiac_issue, equipment
        FROM users WHERE id = ?
        ''', (user_id,))
        profile = c.fetchone()
        conn.close()
        
        if profile:
            # Check if all required fields are filled
            return all(field is not None for field in profile)
        return False
    except Exception as e:
        print(f"Error checking profile completeness: {e}")
        return False

# Mark a workout day as completed
def mark_workout_completed(user_id, workout_plan_id, day_name):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Check if this completion already exists to prevent duplicates
        c.execute('''
        SELECT COUNT(*) FROM workout_completions 
        WHERE user_id = ? AND workout_plan_id = ? AND day_name = ?
        ''', (user_id, workout_plan_id, day_name))
        
        exists = c.fetchone()[0] > 0
        
        if not exists:
            # Only insert if it doesn't already exist
            c.execute('''
            INSERT INTO workout_completions (user_id, workout_plan_id, day_name)
            VALUES (?, ?, ?)
            ''', (user_id, workout_plan_id, day_name))
            print(f"DEBUG: Marked workout completed - user_id: {user_id}, plan_id: {workout_plan_id}, day: {day_name}")
        else:
            print(f"DEBUG: Workout completion already exists - user_id: {user_id}, plan_id: {workout_plan_id}, day: {day_name}")
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error marking workout as completed: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return False

# Check if a workout day is completed
def is_workout_completed(user_id, workout_plan_id, day_name):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('''
        SELECT id FROM workout_completions 
        WHERE user_id = ? AND workout_plan_id = ? AND day_name = ?
        ''', (user_id, workout_plan_id, day_name))
        result = c.fetchone()
        conn.close()
        return result is not None
    except Exception as e:
        print(f"Error checking workout completion: {e}")
        return False

# Get all completed workout days for a user and workout plan
def get_completed_workouts(user_id, workout_plan_id):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('''
        SELECT day_name FROM workout_completions 
        WHERE user_id = ? AND workout_plan_id = ?
        ''', (user_id, workout_plan_id))
        results = c.fetchall()
        conn.close()
        return [row[0] for row in results]
    except Exception as e:
        print(f"Error getting completed workouts: {e}")
        return []

# Get all workout plans for a user
def get_all_workout_plans(user_id):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('''
        SELECT id, plan, schedule, created_at FROM workout_plans 
        WHERE user_id = ? ORDER BY created_at DESC
        ''', (user_id,))
        results = c.fetchall()
        conn.close()
        
        plans = []
        for row in results:
            plans.append({
                'id': row[0],
                'plan': row[1],
                'schedule': json.loads(row[2]),
                'created_at': row[3]
            })
        return plans
    except Exception as e:
        print(f"Error getting all workout plans: {e}")
        return []

# Get all completed workouts across all plans for a user
def get_all_completed_workouts(user_id):
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('''
        SELECT wc.workout_plan_id, wc.day_name, wc.completed_at, wp.plan, wp.created_at
        FROM workout_completions wc
        JOIN workout_plans wp ON wc.workout_plan_id = wp.id
        WHERE wc.user_id = ?
        ORDER BY wc.completed_at DESC
        ''', (user_id,))
        results = c.fetchall()
        conn.close()
        
        completions = []
        for row in results:
            completions.append({
                'workout_plan_id': row[0],
                'day_name': row[1],
                'completed_at': row[2],
                'plan_name': row[3],
                'plan_created_at': row[4]
            })
        return completions
    except Exception as e:
        print(f"Error getting all completed workouts: {e}")
        return []

# Delete a workout plan and its related completions
def delete_workout_plan(user_id, workout_plan_id):
    """
    WARNING: This function deletes workout plans and their completion history.
    Only use this for explicit user deletion requests, NOT for generating new plans.
    """
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        print(f"WARNING: Deleting workout plan - user_id: {user_id}, plan_id: {workout_plan_id}")
        print(f"This will permanently remove the plan and all completion history!")
        
        # First delete related completions to maintain referential integrity
        c.execute('''
        DELETE FROM workout_completions
        WHERE user_id = ? AND workout_plan_id = ?
        ''', (user_id, workout_plan_id))
        
        completions_deleted = c.rowcount
        print(f"DEBUG: Deleted {completions_deleted} workout completions")
        
        # Then delete the plan itself (scoped to this user)
        c.execute('''
        DELETE FROM workout_plans
        WHERE id = ? AND user_id = ?
        ''', (workout_plan_id, user_id))
        
        plans_deleted = c.rowcount
        print(f"DEBUG: Deleted {plans_deleted} workout plan(s)")
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error deleting workout plan: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return False

def save_feedback_analysis(user_id, workout_plan_id, feedback_text, analysis_result):
    """Save feedback analysis results to database"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Debug logging
        print(f"DEBUG: Saving feedback analysis - user_id: {user_id}, workout_plan_id: {workout_plan_id}")
        print(f"DEBUG: Feedback text length: {len(feedback_text) if feedback_text else 0}")
        print(f"DEBUG: Analysis result type: {type(analysis_result)}")
        
        # Convert analysis_result dict to JSON string
        analysis_json = json.dumps(analysis_result) if analysis_result else '{}'
        print(f"DEBUG: Analysis JSON length: {len(analysis_json)}")
        
        c.execute('''
        INSERT INTO feedback_analysis (
            user_id, workout_plan_id, feedback_text, sentiment_label, 
            sentiment_confidence, emotion_label, emotion_confidence, 
            aspects, recommendations, confidence_score, analysis_result, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            workout_plan_id,
            feedback_text,
            analysis_result.get('sentiment', {}).get('label', '') if analysis_result else '',
            analysis_result.get('sentiment', {}).get('confidence', 0) if analysis_result else 0,
            analysis_result.get('emotion', {}).get('label', '') if analysis_result else '',
            analysis_result.get('emotion', {}).get('confidence', 0) if analysis_result else 0,
            json.dumps(analysis_result.get('aspects', [])) if analysis_result else '[]',
            json.dumps(analysis_result.get('recommendations', [])) if analysis_result else '[]',
            analysis_result.get('confidence_score', 0) if analysis_result else 0,
            analysis_json,
            datetime.now().isoformat()
        ))
        
        feedback_id = c.lastrowid
        conn.commit()
        conn.close()
        
        print(f"DEBUG: Successfully saved feedback analysis with ID: {feedback_id}")
        return True
        
    except Exception as e:
        print(f"Error saving feedback analysis: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return False

def repeat_workout(user_id, workout_plan_id, day_name):
    """Mark a previously completed workout as completed again today"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Insert new completion record
        c.execute("""
        INSERT INTO workout_completions (user_id, workout_plan_id, day_name)
        VALUES (?, ?, ?)
        """, (user_id, workout_plan_id, day_name))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error repeating workout: {e}")
        return False

def get_user_feedback_history(user_id, limit=50):
    """Get user's feedback analysis history"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        c.execute('''
        SELECT feedback_text, sentiment_label, sentiment_confidence, 
               emotion_label, emotion_confidence, aspects, recommendations, 
               confidence_score, analysis_result, created_at
        FROM feedback_analysis 
        WHERE user_id = ? 
        ORDER BY created_at DESC 
        LIMIT ?
        ''', (user_id, limit))
        
        results = c.fetchall()
        conn.close()
        
        feedback_history = []
        for row in results:
            try:
                analysis_result = json.loads(row[8]) if row[8] else {}
            except:
                analysis_result = {}
            
            feedback_history.append({
                'feedback_text': row[0],
                'sentiment_label': row[1],
                'sentiment_confidence': row[2],
                'emotion_label': row[3],
                'emotion_confidence': row[4],
                'aspects': json.loads(row[5]) if row[5] else [],
                'recommendations': json.loads(row[6]) if row[6] else [],
                'confidence_score': row[7],
                'analysis_result': analysis_result,
                'created_at': row[9]
            })
        
        return feedback_history
        
    except Exception as e:
        print(f"Error getting feedback history: {e}")
        return []

def calculate_satisfaction_trends(user_id, days=30):
    """Calculate satisfaction trends over time"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Get feedback from last N days
        from datetime import datetime, timedelta
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        c.execute('''
        SELECT sentiment_label, sentiment_confidence, created_at
        FROM feedback_analysis 
        WHERE user_id = ? AND created_at >= ?
        ORDER BY created_at ASC
        ''', (user_id, cutoff_date))
        
        results = c.fetchall()
        conn.close()
        
        trends = []
        for row in results:
            trends.append({
                'sentiment_label': row[0],
                'sentiment_confidence': row[1],
                'analysis_date': row[2][:10]  # Extract date part
            })
        
        return trends
        
    except Exception as e:
        print(f"Error calculating satisfaction trends: {e}")
        return []

def get_common_recommendations(user_id, limit=20):
    """Get most common recommendations for user"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        c.execute('''
        SELECT recommendations, created_at
        FROM feedback_analysis 
        WHERE user_id = ? AND recommendations != '[]'
        ORDER BY created_at DESC
        LIMIT ?
        ''', (user_id, limit))
        
        results = c.fetchall()
        conn.close()
        
        # Parse and aggregate recommendations
        all_recommendations = []
        recommendation_counts = {}
        
        for row in results:
            try:
                recs = json.loads(row[0]) if row[0] else []
                for rec in recs:
                    suggestion = rec.get('suggestion', '')
                    category = rec.get('category', 'general')
                    priority = rec.get('priority', 'medium')
                    
                    key = f"{category}:{suggestion}"
                    if key in recommendation_counts:
                        recommendation_counts[key]['frequency'] += 1
                    else:
                        recommendation_counts[key] = {
                            'suggestion': suggestion,
                            'category': category,
                            'priority': priority,
                            'frequency': 1
                        }
            except:
                continue
        
        # Sort by frequency and return
        common_recs = sorted(recommendation_counts.values(), 
                           key=lambda x: x['frequency'], reverse=True)
        
        return common_recs
        
    except Exception as e:
        print(f"Error getting common recommendations: {e}")
        return []

# Admin User Management Functions
def get_all_users():
    """Get all users for admin management"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('''
        SELECT id, username, email, age, gender, height, weight, 
               fitness_level, goal, diet, cardiac_issue, equipment
        FROM users
        ORDER BY username
        ''')
        users = c.fetchall()
        conn.close()
        
        # Convert to list of dictionaries
        user_list = []
        for user in users:
            user_dict = {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'age': user[3],
                'gender': user[4],
                'height': user[5],
                'weight': user[6],
                'fitness_level': user[7],
                'goal': user[8],
                'diet': user[9],
                'cardiac_issue': user[10],
                'equipment': user[11]
            }
            user_list.append(user_dict)
        
        return user_list
    except Exception as e:
        print(f"Error getting all users: {e}")
        return []

def delete_user(user_id):
    """Delete a user and all associated data"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Delete in order to maintain referential integrity
        # 1. Delete workout completions
        c.execute('DELETE FROM workout_completions WHERE user_id = ?', (user_id,))
        completions_deleted = c.rowcount
        
        # 2. Delete feedback analysis
        c.execute('DELETE FROM feedback_analysis WHERE user_id = ?', (user_id,))
        feedback_deleted = c.rowcount
        
        # 3. Delete workout plans
        c.execute('DELETE FROM workout_plans WHERE user_id = ?', (user_id,))
        plans_deleted = c.rowcount
        
        # 4. Delete user
        c.execute('DELETE FROM users WHERE id = ?', (user_id,))
        user_deleted = c.rowcount
        
        conn.commit()
        conn.close()
        
        if user_deleted > 0:
            print(f"User deleted successfully. Removed: {user_deleted} user, {plans_deleted} plans, {completions_deleted} completions, {feedback_deleted} feedback entries")
            return True, f"User deleted successfully with all associated data"
        else:
            return False, "User not found"
            
    except Exception as e:
        print(f"Error deleting user: {e}")
        return False, f"Error deleting user: {str(e)}"

def admin_create_user(username, email, password, age=None, gender=None, height=None, weight=None, 
                     fitness_level=None, goal=None, diet=None, cardiac_issue=False, equipment=None):
    """Create a new user with full profile (admin function)"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Check if username or email already exists
        c.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
        if c.fetchone():
            conn.close()
            return False, "Username or email already exists"
        
        # Hash password
        hashed_password = hash_password(password)
        
        # Insert new user with full profile
        c.execute('''
        INSERT INTO users (username, email, password, age, gender, height, weight, 
                          fitness_level, goal, diet, cardiac_issue, equipment)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (username, email, hashed_password, age, gender, height, weight, 
              fitness_level, goal, diet, cardiac_issue, equipment))
        
        user_id = c.lastrowid
        conn.commit()
        conn.close()
        
        return True, f"User created successfully with ID: {user_id}"
        
    except Exception as e:
        print(f"Error creating user: {e}")
        return False, f"Error creating user: {str(e)}"

def admin_update_user(user_id, username=None, email=None, age=None, gender=None, height=None, 
                     weight=None, fitness_level=None, goal=None, diet=None, cardiac_issue=None, equipment=None):
    """Update user profile (admin function)"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Build dynamic update query
        update_fields = []
        values = []
        
        if username is not None:
            update_fields.append("username = ?")
            values.append(username)
        if email is not None:
            update_fields.append("email = ?")
            values.append(email)
        if age is not None:
            update_fields.append("age = ?")
            values.append(age)
        if gender is not None:
            update_fields.append("gender = ?")
            values.append(gender)
        if height is not None:
            update_fields.append("height = ?")
            values.append(height)
        if weight is not None:
            update_fields.append("weight = ?")
            values.append(weight)
        if fitness_level is not None:
            update_fields.append("fitness_level = ?")
            values.append(fitness_level)
        if goal is not None:
            update_fields.append("goal = ?")
            values.append(goal)
        if diet is not None:
            update_fields.append("diet = ?")
            values.append(diet)
        if cardiac_issue is not None:
            update_fields.append("cardiac_issue = ?")
            values.append(cardiac_issue)
        if equipment is not None:
            update_fields.append("equipment = ?")
            values.append(equipment)
        
        if not update_fields:
            return False, "No fields to update"
        
        values.append(user_id)
        query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
        
        c.execute(query, values)
        rows_affected = c.rowcount
        conn.commit()
        conn.close()
        
        if rows_affected > 0:
            return True, "User updated successfully"
        else:
            return False, "User not found"
            
    except Exception as e:
        print(f"Error updating user: {e}")
        return False, f"Error updating user: {str(e)}"

def get_user_stats():
    """Get user statistics for admin dashboard"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Total users
        c.execute('SELECT COUNT(*) FROM users')
        total_users = c.fetchone()[0]
        
        # Users by fitness level
        c.execute('SELECT fitness_level, COUNT(*) FROM users GROUP BY fitness_level')
        fitness_levels = dict(c.fetchall())
        
        # Users by goal
        c.execute('SELECT goal, COUNT(*) FROM users GROUP BY goal')
        goals = dict(c.fetchall())
        
        # Users by gender
        c.execute('SELECT gender, COUNT(*) FROM users GROUP BY gender')
        genders = dict(c.fetchall())
        
        # Recent registrations (last 30 days)
        # Note: This assumes you add a created_at column later
        # For now, we'll just return total users
        recent_users = total_users  # Placeholder
        
        conn.close()
        
        return {
            'total_users': total_users,
            'fitness_levels': fitness_levels,
            'goals': goals,
            'genders': genders,
            'recent_users': recent_users
        }
        
    except Exception as e:
        print(f"Error getting user stats: {e}")
        return {
            'total_users': 0,
            'fitness_levels': {},
            'goals': {},
            'genders': {},
            'recent_users': 0
        }