"""
Intelligent Workout Recommendation Engine for FlexIT
==================================================
Converts NLP feedback insights into specific, actionable workout adjustments.
"""

import json
import random
from datetime import datetime
import streamlit as st

class WorkoutRecommendationEngine:
    """Converts AI feedback analysis into specific workout plan modifications"""
    
    def __init__(self):
        self.recommendation_categories = {
            'intensity': ['intensity', 'difficulty', 'hard', 'easy', 'challenging'],
            'duration': ['time', 'duration', 'long', 'short', 'quick'],
            'equipment': ['equipment', 'weights', 'dumbbells', 'machine', 'bodyweight'],
            'progression': ['progress', 'advance', 'beginner', 'intermediate', 'advanced'],
            'variety': ['boring', 'repetitive', 'same', 'different', 'variety'],
            'support': ['help', 'guidance', 'instruction', 'confused', 'unclear'],
            'motivation': ['motivation', 'energy', 'tired', 'exhausted', 'energetic'],
            'recovery': ['sore', 'pain', 'recovery', 'rest', 'muscle']
        }
    
    def generate_recommendations(self, analysis_result):
        """
        Generate specific workout recommendations based on AI analysis
        
        Args:
            analysis_result (dict): Results from feedback analysis
            
        Returns:
            list: List of recommendation dictionaries
        """
        recommendations = []
        
        try:
            sentiment = analysis_result.get('sentiment', {})
            emotion = analysis_result.get('emotion', {})
            aspects = analysis_result.get('aspects', [])
            confidence = analysis_result.get('confidence_score', 0)
            
            # Sentiment-based recommendations
            if sentiment.get('label') == 'negative':
                recommendations.extend(self._generate_negative_sentiment_recommendations(sentiment, aspects))
            elif sentiment.get('label') == 'positive':
                recommendations.extend(self._generate_positive_sentiment_recommendations(sentiment, aspects))
            else:
                recommendations.extend(self._generate_neutral_sentiment_recommendations(aspects))
            
            # Emotion-based recommendations
            emotion_label = emotion.get('label', '').lower()
            if emotion_label in ['frustrated', 'angry', 'disappointed']:
                recommendations.extend(self._generate_frustration_recommendations())
            elif emotion_label in ['happy', 'excited', 'satisfied']:
                recommendations.extend(self._generate_positive_emotion_recommendations())
            elif emotion_label in ['tired', 'exhausted', 'bored']:
                recommendations.extend(self._generate_fatigue_recommendations())
            
            # Aspect-based recommendations
            for aspect in aspects:
                aspect_recs = self._generate_aspect_recommendations(aspect.lower())
                recommendations.extend(aspect_recs)
            
            # Remove duplicates and prioritize
            recommendations = self._prioritize_recommendations(recommendations)
            
            return recommendations[:8]  # Return top 8 recommendations
            
        except Exception as e:
            st.error(f"Error generating recommendations: {str(e)}")
            return self._get_fallback_recommendations()
    
    def _generate_negative_sentiment_recommendations(self, sentiment, aspects):
        """Generate recommendations for negative sentiment feedback"""
        recommendations = []
        confidence = sentiment.get('confidence', 0)
        
        if confidence > 0.8:  # High confidence negative
            recommendations.append({
                'category': 'intensity',
                'priority': 'high',
                'suggestion': 'Reduce workout intensity by 20-30% to improve satisfaction',
                'adjustment_type': 'decrease_intensity',
                'adjustment_value': 0.25
            })
            
            recommendations.append({
                'category': 'duration',
                'priority': 'high',
                'suggestion': 'Shorten workout sessions by 10-15 minutes',
                'adjustment_type': 'decrease_duration',
                'adjustment_value': 0.2
            })
        
        recommendations.append({
            'category': 'support',
            'priority': 'medium',
            'suggestion': 'Add more detailed exercise instructions and form tips',
            'adjustment_type': 'add_guidance',
            'adjustment_value': 1
        })
        
        return recommendations
    
    def _generate_positive_sentiment_recommendations(self, sentiment, aspects):
        """Generate recommendations for positive sentiment feedback"""
        recommendations = []
        confidence = sentiment.get('confidence', 0)
        
        if confidence > 0.8:  # High confidence positive
            recommendations.append({
                'category': 'progression',
                'priority': 'medium',
                'suggestion': 'Gradually increase workout intensity by 10-15%',
                'adjustment_type': 'increase_intensity',
                'adjustment_value': 0.15
            })
            
            recommendations.append({
                'category': 'variety',
                'priority': 'low',
                'suggestion': 'Add new exercise variations to maintain engagement',
                'adjustment_type': 'add_variety',
                'adjustment_value': 2
            })
        
        recommendations.append({
            'category': 'motivation',
            'priority': 'low',
            'suggestion': 'Continue current approach - it\'s working well!',
            'adjustment_type': 'maintain',
            'adjustment_value': 0
        })
        
        return recommendations
    
    def _generate_neutral_sentiment_recommendations(self, aspects):
        """Generate recommendations for neutral sentiment feedback"""
        recommendations = []
        
        recommendations.append({
            'category': 'variety',
            'priority': 'medium',
            'suggestion': 'Add exercise variations to increase engagement',
            'adjustment_type': 'add_variety',
            'adjustment_value': 1
        })
        
        recommendations.append({
            'category': 'progression',
            'priority': 'medium',
            'suggestion': 'Implement progressive overload for continued improvement',
            'adjustment_type': 'progressive_increase',
            'adjustment_value': 0.1
        })
        
        return recommendations
    
    def _generate_frustration_recommendations(self):
        """Generate recommendations for frustrated users"""
        return [
            {
                'category': 'support',
                'priority': 'high',
                'suggestion': 'Provide additional form guidance and exercise modifications',
                'adjustment_type': 'add_guidance',
                'adjustment_value': 1
            },
            {
                'category': 'intensity',
                'priority': 'high',
                'suggestion': 'Reduce complexity and focus on fundamental movements',
                'adjustment_type': 'simplify_exercises',
                'adjustment_value': 1
            }
        ]
    
    def _generate_positive_emotion_recommendations(self):
        """Generate recommendations for positive emotions"""
        return [
            {
                'category': 'progression',
                'priority': 'medium',
                'suggestion': 'Ready for next level - consider increasing challenge',
                'adjustment_type': 'increase_challenge',
                'adjustment_value': 0.1
            },
            {
                'category': 'variety',
                'priority': 'low',
                'suggestion': 'Explore advanced exercise variations',
                'adjustment_type': 'add_advanced_variety',
                'adjustment_value': 1
            }
        ]
    
    def _generate_fatigue_recommendations(self):
        """Generate recommendations for fatigue/tiredness"""
        return [
            {
                'category': 'recovery',
                'priority': 'high',
                'suggestion': 'Add extra rest days and focus on recovery',
                'adjustment_type': 'increase_recovery',
                'adjustment_value': 1
            },
            {
                'category': 'intensity',
                'priority': 'high',
                'suggestion': 'Reduce workout intensity to prevent overtraining',
                'adjustment_type': 'decrease_intensity',
                'adjustment_value': 0.3
            }
        ]
    
    def _generate_aspect_recommendations(self, aspect):
        """Generate recommendations based on specific workout aspects"""
        recommendations = []
        
        if any(keyword in aspect for keyword in ['difficult', 'hard', 'challenging']):
            recommendations.append({
                'category': 'intensity',
                'priority': 'high',
                'suggestion': 'Reduce exercise difficulty or provide easier modifications',
                'adjustment_type': 'decrease_difficulty',
                'adjustment_value': 0.2
            })
        
        elif any(keyword in aspect for keyword in ['easy', 'simple', 'light']):
            recommendations.append({
                'category': 'intensity',
                'priority': 'medium',
                'suggestion': 'Increase exercise intensity or add advanced variations',
                'adjustment_type': 'increase_difficulty',
                'adjustment_value': 0.2
            })
        
        elif any(keyword in aspect for keyword in ['time', 'long', 'duration']):
            recommendations.append({
                'category': 'duration',
                'priority': 'medium',
                'suggestion': 'Optimize workout duration based on feedback',
                'adjustment_type': 'adjust_duration',
                'adjustment_value': 0.15
            })
        
        elif any(keyword in aspect for keyword in ['equipment', 'weights', 'machine']):
            recommendations.append({
                'category': 'equipment',
                'priority': 'medium',
                'suggestion': 'Adjust equipment usage or provide alternatives',
                'adjustment_type': 'modify_equipment',
                'adjustment_value': 1
            })
        
        return recommendations
    
    def _prioritize_recommendations(self, recommendations):
        """Remove duplicates and prioritize recommendations"""
        # Remove duplicates based on category and suggestion
        seen = set()
        unique_recs = []
        
        for rec in recommendations:
            key = (rec['category'], rec['suggestion'])
            if key not in seen:
                seen.add(key)
                unique_recs.append(rec)
        
        # Sort by priority (high -> medium -> low)
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        unique_recs.sort(key=lambda x: priority_order.get(x['priority'], 3))
        
        return unique_recs
    
    def _get_fallback_recommendations(self):
        """Provide fallback recommendations if analysis fails"""
        return [
            {
                'category': 'general',
                'priority': 'medium',
                'suggestion': 'Continue with current workout plan and monitor progress',
                'adjustment_type': 'maintain',
                'adjustment_value': 0
            },
            {
                'category': 'support',
                'priority': 'low',
                'suggestion': 'Focus on proper form and consistent execution',
                'adjustment_type': 'form_focus',
                'adjustment_value': 1
            }
        ]
    
    def apply_recommendations(self, workout_plan, recommendations):
        """
        Apply recommendations to modify workout plan
        
        Args:
            workout_plan (dict): Current workout plan
            recommendations (list): List of recommendations to apply
            
        Returns:
            dict: Modified workout plan
        """
        if not workout_plan or not recommendations:
            return workout_plan
        
        try:
            modified_plan = workout_plan.copy()
            
            for rec in recommendations:
                adjustment_type = rec.get('adjustment_type')
                adjustment_value = rec.get('adjustment_value', 0)
                
                if adjustment_type == 'decrease_intensity':
                    modified_plan = self._adjust_intensity(modified_plan, -adjustment_value)
                elif adjustment_type == 'increase_intensity':
                    modified_plan = self._adjust_intensity(modified_plan, adjustment_value)
                elif adjustment_type == 'decrease_duration':
                    modified_plan = self._adjust_duration(modified_plan, -adjustment_value)
                elif adjustment_type == 'add_variety':
                    modified_plan = self._add_exercise_variety(modified_plan, adjustment_value)
                elif adjustment_type == 'simplify_exercises':
                    modified_plan = self._simplify_exercises(modified_plan)
                elif adjustment_type == 'modify_workout_type':
                    modified_plan = self._modify_workout_type(modified_plan, rec.get('feedback_aspects', []))
            
            return modified_plan
            
        except Exception as e:
            st.error(f"Error applying recommendations: {str(e)}")
            return workout_plan
    
    def _adjust_intensity(self, plan, intensity_change):
        """Adjust workout intensity by modifying sets/reps"""
        if 'schedule' not in plan:
            return plan
        
        for day, workouts in plan['schedule'].items():
            for workout in workouts:
                for exercise in workout.get('exercises', []):
                    current_sets = exercise.get('sets', 3)
                    current_reps = exercise.get('reps', 10)
                    
                    if intensity_change < 0:  # Decrease intensity
                        # Reduce sets first, then reps
                        new_sets = max(1, int(current_sets * (1 + intensity_change)))
                        exercise['sets'] = new_sets
                        
                        # If sets are already low, reduce reps
                        if new_sets <= 2 and isinstance(current_reps, int):
                            new_reps = max(5, int(current_reps * (1 + intensity_change/2)))
                            exercise['reps'] = new_reps
                        
                        # Add rest time for easier recovery
                        if 'rest_seconds' not in exercise:
                            exercise['rest_seconds'] = 60
                        else:
                            exercise['rest_seconds'] = min(120, exercise['rest_seconds'] + 15)
                    
                    else:  # Increase intensity
                        # Increase sets and reps gradually
                        new_sets = min(6, int(current_sets * (1 + intensity_change)))
                        exercise['sets'] = new_sets
                        
                        # Increase reps if they're numeric
                        if isinstance(current_reps, int):
                            new_reps = min(20, int(current_reps * (1 + intensity_change/2)))
                            exercise['reps'] = new_reps
                        
                        # Reduce rest time for higher intensity
                        if 'rest_seconds' in exercise:
                            exercise['rest_seconds'] = max(30, exercise['rest_seconds'] - 10)
                
                # Update workout focus based on intensity change
                if intensity_change < 0:
                    if 'High Intensity' in workout.get('focus', ''):
                        workout['focus'] = workout['focus'].replace('High Intensity', 'Moderate Intensity')
                    elif 'Moderate' in workout.get('focus', ''):
                        workout['focus'] = workout['focus'].replace('Moderate', 'Low Intensity')
                else:
                    if 'Low Intensity' in workout.get('focus', ''):
                        workout['focus'] = workout['focus'].replace('Low Intensity', 'Moderate Intensity')
                    elif 'Moderate' in workout.get('focus', ''):
                        workout['focus'] = workout['focus'].replace('Moderate', 'High Intensity')
        
        return plan
    
    def _adjust_duration(self, plan, duration_change):
        """Adjust workout duration by modifying exercise count and rest periods"""
        if 'schedule' not in plan:
            return plan
        
        for day, workouts in plan['schedule'].items():
            for workout in workouts:
                exercises = workout.get('exercises', [])
                
                if duration_change < 0 and len(exercises) > 2:  # Shorten workout
                    # Remove exercises (keep core exercises)
                    remove_count = max(1, int(len(exercises) * abs(duration_change)))
                    # Remove from the end (usually accessory exercises)
                    workout['exercises'] = exercises[:-remove_count]
                    
                    # Reduce rest periods
                    for exercise in workout['exercises']:
                        if 'rest_seconds' in exercise:
                            exercise['rest_seconds'] = max(30, int(exercise['rest_seconds'] * 0.8))
                
                elif duration_change > 0:  # Extend workout
                    # Add rest periods
                    for exercise in exercises:
                        if 'rest_seconds' not in exercise:
                            exercise['rest_seconds'] = 60
                        else:
                            exercise['rest_seconds'] = min(120, int(exercise['rest_seconds'] * 1.2))
                    
                    # Could add warm-up/cool-down exercises here
                    # This would require access to exercise database
        
        return plan
    
    def _add_exercise_variety(self, plan, variety_count):
        """Add exercise variations and alternatives"""
        if 'schedule' not in plan:
            return plan
        
        # Exercise variation mappings (basic examples)
        exercise_variations = {
            'Push-ups': ['Incline Push-ups', 'Diamond Push-ups', 'Wide-grip Push-ups'],
            'Squats': ['Jump Squats', 'Sumo Squats', 'Single-leg Squats'],
            'Plank': ['Side Plank', 'Plank with Leg Lift', 'Plank to Push-up'],
            'Lunges': ['Reverse Lunges', 'Lateral Lunges', 'Walking Lunges'],
            'Burpees': ['Half Burpees', 'Burpee with Push-up', 'Burpee Box Jump']
        }
        
        for day, workouts in plan['schedule'].items():
            for workout in workouts:
                exercises = workout.get('exercises', [])
                
                # Add variations to existing exercises
                for exercise in exercises:
                    exercise_name = exercise.get('name', '')
                    
                    # Find base exercise name
                    base_exercise = None
                    for base_name in exercise_variations.keys():
                        if base_name.lower() in exercise_name.lower():
                            base_exercise = base_name
                            break
                    
                    if base_exercise and exercise_variations[base_exercise]:
                        # Add variation note
                        variations = exercise_variations[base_exercise]
                        exercise['variations'] = variations[:2]  # Add 2 variations
                        exercise['note'] = f"Try variations: {', '.join(variations[:2])}"
        
        return plan
    
    def _simplify_exercises(self, plan):
        """Simplify exercises by providing easier alternatives"""
        if 'schedule' not in plan:
            return plan
        
        # Exercise simplification mappings
        simplifications = {
            'Push-ups': {'name': 'Knee Push-ups', 'modification': 'Perform on knees'},
            'Pull-ups': {'name': 'Assisted Pull-ups', 'modification': 'Use resistance band'},
            'Burpees': {'name': 'Step-back Burpees', 'modification': 'Step back instead of jumping'},
            'Jump Squats': {'name': 'Regular Squats', 'modification': 'Remove jumping motion'},
            'Mountain Climbers': {'name': 'Slow Mountain Climbers', 'modification': 'Reduce speed'},
            'Plank': {'name': 'Knee Plank', 'modification': 'Support on knees and forearms'}
        }
        
        for day, workouts in plan['schedule'].items():
            for workout in workouts:
                exercises = workout.get('exercises', [])
                
                for exercise in exercises:
                    exercise_name = exercise.get('name', '')
                    
                    # Check if exercise needs simplification
                    for complex_exercise, simple_version in simplifications.items():
                        if complex_exercise.lower() in exercise_name.lower():
                            exercise['name'] = simple_version['name']
                            exercise['modification'] = simple_version['modification']
                            exercise['difficulty_level'] = 'Beginner'
                            
                            # Reduce sets/reps for simplified exercises
                            if exercise.get('sets', 0) > 2:
                                exercise['sets'] = max(2, exercise['sets'] - 1)
                            if isinstance(exercise.get('reps'), int) and exercise['reps'] > 8:
                                exercise['reps'] = max(5, exercise['reps'] - 3)
                            break
        
        return plan
    
    def _modify_workout_type(self, plan, feedback_aspects):
        """Modify workout type based on feedback aspects"""
        if 'schedule' not in plan:
            return plan
        
        # Analyze feedback for workout type preferences
        cardio_keywords = ['cardio', 'running', 'endurance', 'stamina']
        strength_keywords = ['strength', 'weights', 'muscle', 'lifting']
        flexibility_keywords = ['stretch', 'flexibility', 'mobility', 'tight']
        
        for day, workouts in plan['schedule'].items():
            for workout in workouts:
                current_focus = workout.get('focus', '').lower()
                
                # Adjust focus based on feedback
                for aspect in feedback_aspects:
                    aspect_lower = aspect.lower()
                    
                    if any(keyword in aspect_lower for keyword in cardio_keywords):
                        if 'strength' in current_focus:
                            workout['focus'] = current_focus.replace('strength', 'cardio endurance')
                    
                    elif any(keyword in aspect_lower for keyword in strength_keywords):
                        if 'cardio' in current_focus:
                            workout['focus'] = current_focus.replace('cardio', 'strength building')
                    
                    elif any(keyword in aspect_lower for keyword in flexibility_keywords):
                        # Add flexibility component
                        workout['focus'] += ' with flexibility'
                        
                        # Add stretching exercises
                        stretching_exercise = {
                            'name': 'Dynamic Stretching',
                            'sets': 1,
                            'reps': '30 seconds each',
                            'type': 'flexibility',
                            'rest_seconds': 15
                        }
                        workout['exercises'].append(stretching_exercise)
        
        return plan

# Create global instance
recommendation_engine = WorkoutRecommendationEngine()
