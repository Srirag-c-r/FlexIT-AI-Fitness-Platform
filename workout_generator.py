import random

def generate_workout_plan(age, gender, height, weight, fitness_level, goal, diet, cardiac_issue, equipment, feedback_recommendations=None):
    """Generate a complete workout plan with ML prediction and schedule, optionally incorporating feedback"""
    import streamlit as st
    
    try:
        from model import load_model, predict_plan
        from workout_recommendations import WorkoutRecommendationEngine
        
        # Prepare user data for ML prediction
        user_data = {
            'Age': age,
            'Gender': gender,
            'Height_cm': height,
            'Weight_kg': weight,
            'Fitness_Level': fitness_level,
            'Goal': goal,
            'Diet_Preference': diet,
            'Cardiac_Issue': cardiac_issue,
            'Equipment_Access': equipment
        }
        
        # Load model and predict plan
        try:
            model = load_model()
            plan = predict_plan(model, user_data)
            st.write(f"🔍 DEBUG: ML model predicted plan: {plan}")
        except Exception as e:
            st.warning(f"ML model unavailable, using fallback plan selection. Error: {str(e)}")
            # Enhanced fallback plan selection with more variety
            if fitness_level == 'Beginner':
                if goal == 'Fat Loss':
                    plan = 'Plan A'  # Cardio focus
                elif goal in ['Strength', 'Muscle Gain']:
                    plan = 'Plan C'  # Beginner strength
                else:
                    plan = 'Plan A'  # Default cardio
            elif fitness_level == 'Intermediate':
                if goal == 'Fat Loss':
                    plan = 'Plan B'  # HIIT focus
                elif goal in ['Strength', 'Muscle Gain']:
                    plan = 'Plan D'  # Intermediate strength
                elif goal == 'Endurance':
                    plan = 'Plan E'  # Endurance focus
                else:
                    plan = 'Plan C'  # Balanced
            else:  # Advanced
                if goal in ['Strength', 'Power']:
                    plan = 'Plan F'  # Advanced strength
                elif goal == 'Endurance':
                    plan = 'Plan E'  # Advanced endurance
                elif goal == 'Fat Loss':
                    plan = 'Plan D'  # Advanced fat loss
                else:
                    plan = 'Plan E'  # Default advanced
            
            st.write(f"🔍 DEBUG: Fallback selected plan: {plan} (Fitness: {fitness_level}, Goal: {goal})")
        
        # Create recommendation engine
        recommendation_engine = WorkoutRecommendationEngine()
        
        # Modify plan based on feedback if provided (adjust plan difficulty/progression)
        if feedback_recommendations and isinstance(feedback_recommendations, list):
            try:
                # Adjust the high-level plan selection first based on feedback signals
                plan = adjust_plan_based_on_feedback(plan, feedback_recommendations)
            except Exception as e:
                st.warning(f"Note: Could not adjust plan based on feedback. Proceeding with base plan. ({str(e)})")
        
        # Load exercise data
        try:
            # Import json and load exercises directly to avoid circular import
            import json
            import os
            
            # Check if exercise file exists
            exercise_file = "workout/dist/exercises.json"
            if not os.path.exists(exercise_file):
                st.error(f"Exercise data file not found: {exercise_file}")
                return None
                
            with open(exercise_file, "r") as f:
                exercises = json.load(f)
        except Exception as e:
            st.error(f"Failed to load exercise data: {str(e)}")
            return None
        
        # Generate workout schedule with feedback considerations
        try:
            workout_schedule = generate_workout_schedule(plan, user_data, exercises, feedback_recommendations)
        except Exception as e:
            st.error(f"Failed to generate workout schedule: {str(e)}")
            return None
        
        return {
            'plan': plan,
            'schedule': workout_schedule
        }
        
    except Exception as e:
        st.error(f"Critical error in generate_workout_plan: {str(e)}")
        import traceback
        st.code(traceback.format_exc())
        return None

def adjust_plan_based_on_feedback(plan, recommendations):
    """Adjust the ML-predicted plan based on feedback recommendations"""
    # Plan progression based on feedback sentiment
    plan_progression = {
        'Plan A': 'Plan B',  # Cardio -> HIIT (increase intensity)
        'Plan B': 'Plan C',  # HIIT -> Hypertrophy (more strength focus)
        'Plan C': 'Plan D',  # Hypertrophy -> Power (advanced)
        'Plan D': 'Plan E',  # Power -> Functional
        'Plan E': 'Plan F',  # Functional -> Sport Specific
        'Plan F': 'Plan A'   # Sport Specific -> Cardio (cycle back)
    }
    
    plan_regression = {
        'Plan F': 'Plan E',  # Sport Specific -> Functional (decrease intensity)
        'Plan E': 'Plan D',  # Functional -> Power
        'Plan D': 'Plan C',  # Power -> Hypertrophy
        'Plan C': 'Plan B',  # Hypertrophy -> HIIT
        'Plan B': 'Plan A',  # HIIT -> Cardio (easier)
        'Plan A': 'Plan A'   # Cardio stays (minimum)
    }
    
    for rec in recommendations:
        rec_type = rec.get('type', '')
        priority = rec.get('priority', 'medium')
        
        if rec_type == 'intensity_adjustment' and priority == 'high':
            action = rec.get('action', '').lower()
            if 'reduce' in action or 'decrease' in action:
                # Move to easier plan
                plan = plan_regression.get(plan, plan)
            elif 'increase' in action or 'progression' in rec_type:
                # Move to harder plan
                plan = plan_progression.get(plan, plan)
        
        elif rec_type == 'progression' and priority in ['medium', 'high']:
            # User is ready for progression
            plan = plan_progression.get(plan, plan)
    
    return plan

def generate_workout_schedule(plan, user_data, exercises, feedback_recommendations=None):
    """Generate a 7-day workout schedule based on the predicted plan and user data"""
    # Define workout focus for each plan with unique characteristics
    plan_focus = {
        'Plan A': ['Cardio', 'Basic Strength', 'Flexibility'],           # Beginner Cardio Focus
        'Plan B': ['HIIT', 'Circuit Training', 'Core Stability'],        # Intermediate HIIT
        'Plan C': ['Hypertrophy', 'Progressive Overload', 'Mobility'],   # Strength Building
        'Plan D': ['Power Training', 'Explosive Movement', 'Recovery'],   # Advanced Power
        'Plan E': ['Functional Fitness', 'Endurance', 'Balance'],        # Functional Training
        'Plan F': ['Sport Performance', 'Agility', 'Competition Prep']   # Elite/Sport Specific
    }
    
    # Define muscle groups
    muscle_groups = {
        'Upper Body': ['chest', 'shoulders', 'triceps', 'biceps', 'forearms'],
        'Lower Body': ['quadriceps', 'hamstrings', 'calves', 'glutes'],
        'Core': ['abdominals', 'lower back'],
        'Back': ['lats', 'middle back', 'traps', 'lower back'],
        'Full Body': ['quadriceps', 'hamstrings', 'chest', 'back', 'shoulders']
    }
    
    # Filter exercises based on user's equipment access
    equipment_mapping = {
        'Gym Access': ['barbell', 'dumbbell', 'machine', 'cable', 'body only', 'other', 'kettlebells', 'bands', 'medicine ball', 'exercise ball', 'foam roll'],
        'Home Gym (Dumbbells/Bands)': ['dumbbell', 'body only', 'bands', 'kettlebells', 'medicine ball', 'exercise ball', 'foam roll'],
        'Limited Equipment': ['dumbbell', 'body only', 'bands', 'medicine ball'],
        'Bodyweight Only': ['body only']
    }
    
    available_equipment = equipment_mapping.get(user_data['Equipment_Access'], [])
    filtered_exercises = [ex for ex in exercises if (ex.get('equipment') or '').lower() in [eq.lower() for eq in available_equipment]]
    
    # Filter exercises based on fitness level
    level_mapping = {
        'Beginner': ['beginner'],
        'Intermediate': ['beginner', 'intermediate'],
        'Advanced': ['beginner', 'intermediate', 'advanced']
    }
    
    allowed_levels = level_mapping[user_data['Fitness_Level']]
    filtered_exercises = [ex for ex in filtered_exercises if ex.get('level', '').lower() in allowed_levels]
    
    # Adjust for cardiac issues
    if user_data['Cardiac_Issue']:
        # Exclude high-intensity exercises for people with cardiac issues
        filtered_exercises = [ex for ex in filtered_exercises if ex.get('category', '').lower() != 'plyometrics']
    
    # Create workout schedule
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    schedule = {}
    
    # Get focus areas for the selected plan
    focus_areas = plan_focus.get(plan, plan_focus['Plan A'])
    
    # Create unique workout assignments based on plan type
    if plan == 'Plan A':  # Beginner Cardio Focus
        workout_assignments = {
            'Monday': {'focus': 'Cardio Basics', 'type': 'Low Impact Cardio'},
            'Tuesday': {'focus': 'Basic Strength', 'type': 'Bodyweight Training'},
            'Wednesday': {'focus': 'Flexibility', 'type': 'Stretching & Mobility'},
            'Thursday': {'focus': 'Walking/Light Cardio', 'type': 'Active Recovery'},
            'Friday': {'focus': 'Full Body Basics', 'type': 'Beginner Circuit'},
            'Saturday': {'focus': 'Core Basics', 'type': 'Core Stability'},
            'Sunday': {'focus': 'Recovery', 'type': 'Gentle Stretching'}
        }
    elif plan == 'Plan B':  # Intermediate HIIT
        workout_assignments = {
            'Monday': {'focus': 'HIIT Upper', 'type': 'High Intensity Intervals'},
            'Tuesday': {'focus': 'HIIT Lower', 'type': 'Explosive Movements'},
            'Wednesday': {'focus': 'Circuit Training', 'type': 'Full Body Circuit'},
            'Thursday': {'focus': 'Core HIIT', 'type': 'Core Intensive'},
            'Friday': {'focus': 'Cardio Intervals', 'type': 'Interval Training'},
            'Saturday': {'focus': 'Strength Circuit', 'type': 'Resistance Circuit'},
            'Sunday': {'focus': 'Active Recovery', 'type': 'Light Movement'}
        }
    elif plan == 'Plan C':  # Strength Building
        workout_assignments = {
            'Monday': {'focus': 'Upper Push', 'type': 'Chest & Shoulders'},
            'Tuesday': {'focus': 'Lower Power', 'type': 'Legs & Glutes'},
            'Wednesday': {'focus': 'Upper Pull', 'type': 'Back & Biceps'},
            'Thursday': {'focus': 'Core Strength', 'type': 'Core Stability'},
            'Friday': {'focus': 'Full Body Strength', 'type': 'Compound Movements'},
            'Saturday': {'focus': 'Accessory Work', 'type': 'Isolation Exercises'},
            'Sunday': {'focus': 'Mobility', 'type': 'Stretching & Recovery'}
        }
    elif plan == 'Plan D':  # Advanced Power
        workout_assignments = {
            'Monday': {'focus': 'Power Upper', 'type': 'Explosive Push'},
            'Tuesday': {'focus': 'Power Lower', 'type': 'Plyometric Training'},
            'Wednesday': {'focus': 'Olympic Movements', 'type': 'Complex Training'},
            'Thursday': {'focus': 'Speed & Agility', 'type': 'Athletic Performance'},
            'Friday': {'focus': 'Power Endurance', 'type': 'Metabolic Training'},
            'Saturday': {'focus': 'Recovery Training', 'type': 'Active Recovery'},
            'Sunday': {'focus': 'Restoration', 'type': 'Deep Recovery'}
        }
    elif plan == 'Plan E':  # Functional Training
        workout_assignments = {
            'Monday': {'focus': 'Functional Upper', 'type': 'Movement Patterns'},
            'Tuesday': {'focus': 'Functional Lower', 'type': 'Locomotion'},
            'Wednesday': {'focus': 'Balance & Stability', 'type': 'Proprioception'},
            'Thursday': {'focus': 'Endurance Training', 'type': 'Cardiovascular'},
            'Friday': {'focus': 'Integrated Movement', 'type': 'Multi-Planar'},
            'Saturday': {'focus': 'Functional Strength', 'type': 'Real-World Movements'},
            'Sunday': {'focus': 'Recovery Flow', 'type': 'Restorative Movement'}
        }
    elif plan == 'Plan F':  # Elite/Sport Specific
        workout_assignments = {
            'Monday': {'focus': 'Sport Power', 'type': 'Competition Prep'},
            'Tuesday': {'focus': 'Agility Training', 'type': 'Sport-Specific Drills'},
            'Wednesday': {'focus': 'Performance Strength', 'type': 'Elite Training'},
            'Thursday': {'focus': 'Speed Development', 'type': 'Athletic Performance'},
            'Friday': {'focus': 'Competition Simulation', 'type': 'Sport Practice'},
            'Saturday': {'focus': 'Peak Performance', 'type': 'Competition Ready'},
            'Sunday': {'focus': 'Elite Recovery', 'type': 'Professional Recovery'}
        }
    else:  # Default fallback
        workout_assignments = {
            'Monday': {'focus': 'Upper Body', 'type': focus_areas[0]},
            'Tuesday': {'focus': 'Lower Body', 'type': focus_areas[1]},
            'Wednesday': {'focus': 'Core', 'type': focus_areas[2]},
            'Thursday': {'focus': 'Back', 'type': focus_areas[0]},
            'Friday': {'focus': 'Full Body', 'type': focus_areas[1]},
            'Saturday': {'focus': 'Upper Body', 'type': focus_areas[2]},
            'Sunday': {'focus': 'Recovery', 'type': 'Flexibility'}
        }
    
    # Modify workout assignments based on feedback
    if feedback_recommendations:
        workout_assignments = apply_feedback_to_schedule(workout_assignments, feedback_recommendations)
    
    for day in days:
        day_focus = workout_assignments[day]['focus']
        workout_type = workout_assignments[day]['type']
        
        # Rest day on Sunday
        if day == 'Sunday':
            schedule[day] = [{
                'focus': 'Recovery',
                'exercises': select_exercises(filtered_exercises, ['stretching'], 3, feedback_recommendations=feedback_recommendations)
            }]
            continue
        
        # Select target muscles based on day focus
        target_muscles = muscle_groups.get(day_focus, [])
        
        # Morning workout - pass feedback recommendations
        morning_exercises = select_exercises(filtered_exercises, target_muscles, 3, feedback_recommendations=feedback_recommendations)
        
        # Afternoon workout - pass feedback recommendations
        afternoon_exercises = select_exercises(filtered_exercises, target_muscles, 2, exclude_ids=[ex.get('id') for ex in morning_exercises if ex.get('id')], feedback_recommendations=feedback_recommendations)
        
        # Evening workout - focus on flexibility/mobility with feedback
        evening_exercises = select_exercises(filtered_exercises, ['stretching'], 2, feedback_recommendations=feedback_recommendations)
        
        schedule[day] = [
            {'focus': f"Morning {day_focus}", 'exercises': morning_exercises},
            {'focus': f"Afternoon {day_focus}", 'exercises': afternoon_exercises},
            {'focus': "Evening Flexibility", 'exercises': evening_exercises}
        ]
    
    return schedule

def apply_feedback_to_schedule(workout_assignments, feedback_recommendations):
    """Apply feedback recommendations to modify workout schedule"""
    modified_assignments = workout_assignments.copy()
    
    for rec in feedback_recommendations:
        rec_type = rec.get('type', '')
        priority = rec.get('priority', 'medium')
        action = rec.get('action', '').lower()
        
        # Adjust workout focus based on feedback
        if rec_type == 'muscle_focus_adjustment' and priority in ['medium', 'high']:
            if 'upper body' in action:
                # Add more upper body days
                modified_assignments['Wednesday']['focus'] = 'Upper Body'
            elif 'lower body' in action:
                # Add more lower body days
                modified_assignments['Thursday']['focus'] = 'Lower Body'
            elif 'core' in action:
                # Add more core focus
                modified_assignments['Saturday']['focus'] = 'Core'
        
        # Adjust workout intensity
        elif rec_type == 'intensity_adjustment':
            if 'reduce' in action or 'easier' in action:
                # Make workouts easier - more recovery
                modified_assignments['Saturday']['focus'] = 'Recovery'
            elif 'increase' in action or 'harder' in action:
                # Make workouts harder - less recovery
                modified_assignments['Sunday']['focus'] = 'Full Body'
        
        # Adjust workout variety (legacy support)
        elif rec_type == 'variety_adjustment' and 'more' in action:
            # Rotate focus areas for more variety
            modified_assignments['Wednesday']['focus'] = 'Full Body'
            modified_assignments['Friday']['focus'] = 'Core'

        # Map new analyzer recommendation types to schedule tweaks
        # Increase variety and engagement
        elif rec_type == 'variety_enhancement':
            modified_assignments['Wednesday']['focus'] = 'Full Body'
            modified_assignments['Friday']['focus'] = 'Core'

        # Add guidance/support -> slightly easier mid-week or more core/form work
        elif rec_type == 'support_adjustment':
            modified_assignments['Wednesday']['focus'] = 'Core'

        # Difficulty concerns -> add more recovery on weekend
        elif rec_type == 'difficulty_adjustment':
            modified_assignments['Saturday']['focus'] = 'Recovery'

        # Time optimization -> make a mid-week lighter/recovery day
        elif rec_type == 'time_optimization':
            modified_assignments['Wednesday']['focus'] = 'Recovery'

        # Energy management -> include extra recovery to manage fatigue
        elif rec_type == 'energy_management':
            modified_assignments['Thursday']['focus'] = 'Recovery'

        # Pattern optimization -> rotate focuses to avoid repetition
        elif rec_type == 'pattern_optimization':
            modified_assignments['Tuesday']['focus'] = 'Full Body'
            modified_assignments['Friday']['focus'] = 'Core'

        # Maintenance/general improvements -> keep schedule; no-op
        elif rec_type in ['maintenance', 'general_improvement']:
            pass

    return modified_assignments

def select_exercises(exercises, target_muscles, count, exclude_ids=None, feedback_recommendations=None):
    """Select exercises targeting specific muscle groups with feedback-based adjustments"""
    if exclude_ids is None:
        exclude_ids = []
    
    # Filter exercises by target muscles
    matching_exercises = []
    
    for ex in exercises:
        if ex.get('id') in exclude_ids:
            continue
            
        primary = ex.get('primaryMuscles', [])
        secondary = ex.get('secondaryMuscles', [])
        
        # Check if any target muscle is in primary or secondary muscles
        if any(muscle.lower() in [m.lower() for m in primary + secondary] for muscle in target_muscles):
            matching_exercises.append(ex)
    
    # If not enough exercises match, add some random ones
    if len(matching_exercises) < count:
        remaining = [ex for ex in exercises if ex.get('id') not in exclude_ids and ex not in matching_exercises]
        matching_exercises.extend(random.sample(remaining, min(count - len(matching_exercises), len(remaining))))
    
    # Select random exercises from matching ones
    selected = random.sample(matching_exercises, min(count, len(matching_exercises)))
    
    # Apply feedback-based modifications to sets and reps
    intensity_modifier = get_intensity_modifier(feedback_recommendations)
    difficulty_modifier = get_difficulty_modifier(feedback_recommendations)
    
    # Add sets and reps based on exercise type with feedback adjustments
    for ex in selected:
        category = ex.get('category', '').lower()
        
        if category == 'strength':
            base_sets = random.randint(3, 5)
            base_reps = random.randint(8, 12)
            
            # Apply feedback modifications
            ex['sets'] = max(1, int(base_sets * intensity_modifier))
            ex['reps'] = max(1, int(base_reps * difficulty_modifier))
            
        elif category == 'cardio':
            base_duration = random.randint(15, 30)
            ex['sets'] = 1
            ex['reps'] = f"{max(5, int(base_duration * intensity_modifier))} minutes"
            
        elif category == 'stretching':
            base_sets = random.randint(2, 3)
            base_duration = random.randint(20, 60)
            ex['sets'] = max(1, int(base_sets * intensity_modifier))
            ex['reps'] = f"{max(10, int(base_duration * difficulty_modifier))} seconds"
            
        else:
            base_sets = random.randint(2, 4)
            base_reps = random.randint(10, 15)
            ex['sets'] = max(1, int(base_sets * intensity_modifier))
            ex['reps'] = max(1, int(base_reps * difficulty_modifier))
    
    return selected

def get_intensity_modifier(feedback_recommendations):
    """Calculate intensity modifier based on feedback recommendations"""
    if not feedback_recommendations:
        return 1.0
    
    modifier = 1.0
    for rec in feedback_recommendations:
        rec_type = rec.get('type', '')
        action = rec.get('action', '').lower()
        priority = rec.get('priority', 'medium')
        
        # Adjust intensity based on feedback
        if rec_type == 'intensity_adjustment':
            if 'reduce' in action or 'easier' in action or 'decrease' in action:
                modifier *= 0.7  # Reduce by 30%
            elif 'increase' in action or 'harder' in action or 'challenging' in action:
                modifier *= 1.3  # Increase by 30%
        
        # High priority recommendations have stronger impact
        if priority == 'high':
            if 'too easy' in action or 'boring' in action:
                modifier *= 1.4
            elif 'too hard' in action or 'difficult' in action:
                modifier *= 0.6
    
    return max(0.5, min(2.0, modifier))  # Cap between 0.5x and 2.0x

def get_difficulty_modifier(feedback_recommendations):
    """Calculate difficulty modifier for reps/duration based on feedback"""
    if not feedback_recommendations:
        return 1.0
    
    modifier = 1.0
    for rec in feedback_recommendations:
        rec_type = rec.get('type', '')
        action = rec.get('action', '').lower()
        priority = rec.get('priority', 'medium')
        
        # Adjust difficulty based on feedback
        if rec_type == 'difficulty_adjustment' or rec_type == 'intensity_adjustment':
            if 'easy' in action or 'light' in action:
                modifier *= 1.2  # More reps/duration
            elif 'hard' in action or 'heavy' in action:
                modifier *= 0.8  # Fewer reps/duration
        
        # Progression recommendations
        if rec_type == 'progression':
            modifier *= 1.15  # Slight increase for progression
        
        # Support/guidance needed
        if rec_type == 'support_adjustment':
            modifier *= 0.9  # Slightly easier
    
    return max(0.6, min(1.8, modifier))  # Cap between 0.6x and 1.8x