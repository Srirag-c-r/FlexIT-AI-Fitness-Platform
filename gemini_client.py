"""
Gemini AI Client for FlexIT Nutrition and Meal Planning
======================================================
Handles all Gemini API interactions for personalized meal suggestions,
grocery lists, and nutrition guidance aligned with workout plans.
"""

import os
import json
import streamlit as st
from datetime import datetime, timedelta
import google.generativeai as genai
from typing import Dict, List, Optional, Any

class GeminiNutritionClient:
    """Gemini AI client for nutrition and meal planning features"""
    
    def __init__(self):
        self.model = None
        self.api_key = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Gemini client with API key from secrets, environment, or .env file"""
        try:
            # Try to get API key from multiple sources
            api_key = None
            
            # 1. Try Streamlit secrets first
            if hasattr(st, 'secrets') and 'GOOGLE_API_KEY' in st.secrets:
                api_key = st.secrets['GOOGLE_API_KEY']
                print("✅ API key loaded from Streamlit secrets")
            
            # 2. Try environment variable
            elif 'GOOGLE_API_KEY' in os.environ:
                api_key = os.environ['GOOGLE_API_KEY']
                print("✅ API key loaded from environment variable")
            
            # 3. Try .env file
            else:
                try:
                    env_path = os.path.join(os.path.dirname(__file__), '.env')
                    if os.path.exists(env_path):
                        with open(env_path, 'r') as f:
                            for line in f:
                                if line.startswith('GOOGLE_API_KEY='):
                                    api_key = line.split('=', 1)[1].strip()
                                    print("✅ API key loaded from .env file")
                                    break
                except Exception as e:
                    print(f"Could not read .env file: {e}")
            
            if not api_key:
                print("❌ No API key found in any location")
                print("   Checked: Streamlit secrets, environment variable, .env file")
                return
            
            self.api_key = api_key
            
            # Configure Gemini
            genai.configure(api_key=self.api_key)
            
            # Try different model names in order of preference
            model_names = [
                'gemini-1.5-flash-latest',
                'gemini-1.5-flash',
                'gemini-1.5-flash-001',
                'gemini-1.5-pro-latest',
                'gemini-1.5-pro',
                'gemini-pro-latest',
                'gemini-pro'
            ]
            
            self.model = None  # Reset model to None
            
            for model_name in model_names:
                try:
                    test_model = genai.GenerativeModel(model_name)
                    # Test the model with a simple request
                    test_response = test_model.generate_content("Hello")
                    # If we get here, the model works
                    self.model = test_model
                    print(f"✅ Gemini client initialized successfully with model: {model_name}")
                    break
                except Exception as model_error:
                    print(f"❌ Failed to initialize model {model_name}: {str(model_error)}")
                    continue
            
            if not self.model:
                print("❌ Failed to initialize any Gemini model")
                print("   All model attempts failed. API may be unavailable or API key invalid.")
                return
            
        except Exception as e:
            print(f"Failed to initialize Gemini client: {str(e)}")
            self.model = None
    
    def is_available(self) -> bool:
        """Check if Gemini client is available"""
        return self.model is not None and self.api_key is not None
    
    def list_available_models(self) -> List[str]:
        """List available Gemini models for debugging"""
        if not self.api_key:
            return []
        
        try:
            models = genai.list_models()
            model_names = []
            for model in models:
                if 'generateContent' in model.supported_generation_methods:
                    model_names.append(model.name)
            return model_names
        except Exception as e:
            print(f"Error listing models: {str(e)}")
            return []
    
    def reinitialize(self) -> bool:
        """Reinitialize the client - useful for troubleshooting"""
        try:
            self._initialize_client()
            return self.is_available()
        except Exception as e:
            print(f"Reinitialization failed: {str(e)}")
            return False
    
    def get_current_model_name(self) -> str:
        """Get the name of the currently initialized model"""
        if self.model:
            return getattr(self.model, '_model_name', 'Unknown')
        return 'None'
    
    def generate_weekly_meal_plan(self, user_profile: Dict, workout_plan: Dict) -> Dict:
        """
        Generate a personalized weekly meal plan aligned with workout schedule
        
        Args:
            user_profile: User's profile data (age, gender, goal, diet preference, etc.)
            workout_plan: Current workout plan with schedule
            
        Returns:
            Dict containing meal plan, grocery list, and alternatives
        """
        if not self.is_available():
            return self._fallback_meal_plan(user_profile)
        
        try:
            # Build context prompt
            context = self._build_nutrition_context(user_profile, workout_plan)
            
            prompt = f"""
            {context}
            
            Generate a personalized 7-day meal plan with the following structure:
            
            {{
                "meal_plan": {{
                    "Monday": {{
                        "breakfast": {{"name": "...", "calories": 400, "protein": 25, "carbs": 45, "fat": 15}},
                        "lunch": {{"name": "...", "calories": 500, "protein": 30, "carbs": 50, "fat": 20}},
                        "dinner": {{"name": "...", "calories": 600, "protein": 35, "carbs": 60, "fat": 25}},
                        "snacks": [{{"name": "...", "calories": 200, "protein": 10, "carbs": 20, "fat": 8}}]
                    }},
                    // ... repeat for all 7 days
                }},
                "grocery_list": {{
                    "proteins": ["chicken breast", "eggs", "..."],
                    "carbohydrates": ["oats", "brown rice", "..."],
                    "vegetables": ["broccoli", "spinach", "..."],
                    "fruits": ["bananas", "berries", "..."],
                    "fats": ["olive oil", "avocado", "..."],
                    "pantry": ["spices", "herbs", "..."]
                }},
                "meal_alternatives": {{
                    "breakfast_options": ["Option 1", "Option 2", "Option 3"],
                    "lunch_options": ["Option 1", "Option 2", "Option 3"],
                    "dinner_options": ["Option 1", "Option 2", "Option 3"],
                    "snack_options": ["Option 1", "Option 2", "Option 3"]
                }},
                "nutrition_tips": [
                    "Pre-workout: ...",
                    "Post-workout: ...",
                    "Rest days: ..."
                ]
            }}
            
            Requirements:
            - Align meal timing with workout schedule (higher carbs on workout days)
            - Respect dietary restrictions strictly
            - Include pre/post workout nutrition guidance
            - Provide realistic, simple meal options
            - Calculate approximate macros for each meal
            - Suggest 3 alternatives for each meal type
            - Generate organized grocery list by category
            
            Return ONLY the JSON structure, no additional text.
            """
            
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            meal_data = json.loads(response.text.strip())
            
            # Add metadata
            meal_data['generated_at'] = datetime.now().isoformat()
            meal_data['user_goal'] = user_profile.get('goal', 'General Health')
            meal_data['diet_preference'] = user_profile.get('diet', 'No Specific Preference')
            
            return meal_data
            
        except json.JSONDecodeError as e:
            st.error(f"Failed to parse meal plan response: {str(e)}")
            st.info("🔄 Using fallback meal plan instead")
            return self._fallback_meal_plan(user_profile)
        except Exception as e:
            error_msg = str(e)
            st.error(f"Error generating meal plan: {error_msg}")
            
            # Provide specific guidance for common errors
            if "404" in error_msg or "not found" in error_msg.lower():
                st.warning("🔧 **Model Issue Detected**: The AI model may not be available. This could be due to:")
                st.write("• Model name changes in the API")
                st.write("• API version compatibility issues")
                st.write("• Temporary service unavailability")
                st.info("💡 **Solution**: Using fallback meal plan. The app will continue to work normally.")
            elif "api key" in error_msg.lower() or "authentication" in error_msg.lower():
                st.warning("🔑 **API Key Issue**: Please check your Google API key configuration")
            elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
                st.warning("📊 **Usage Limit**: API quota may be exceeded. Try again later.")
            
            st.info("🔄 Using fallback meal plan instead")
            return self._fallback_meal_plan(user_profile)
    
    def get_meal_swaps(self, original_meal: str, dietary_restrictions: List[str], goal: str) -> List[str]:
        """
        Get alternative meal suggestions for a specific meal
        
        Args:
            original_meal: The meal to find alternatives for
            dietary_restrictions: List of dietary restrictions
            goal: User's fitness goal
            
        Returns:
            List of alternative meal suggestions
        """
        if not self.is_available():
            return self._fallback_meal_swaps(original_meal)
        
        try:
            prompt = f"""
            Suggest 5 alternative meals for: "{original_meal}"
            
            Constraints:
            - Dietary restrictions: {', '.join(dietary_restrictions) if dietary_restrictions else 'None'}
            - Fitness goal: {goal}
            - Similar nutritional profile
            - Easy to prepare
            - Realistic ingredients
            
            Return as a simple JSON array of meal names:
            ["Alternative 1", "Alternative 2", "Alternative 3", "Alternative 4", "Alternative 5"]
            """
            
            response = self.model.generate_content(prompt)
            alternatives = json.loads(response.text.strip())
            
            return alternatives if isinstance(alternatives, list) else []
            
        except Exception as e:
            error_msg = str(e)
            st.warning(f"Error getting meal swaps: {error_msg}")
            
            # Provide specific guidance for common errors
            if "404" in error_msg or "not found" in error_msg.lower():
                st.info("🔄 **Model Issue**: Using fallback meal alternatives instead")
            elif "api key" in error_msg.lower() or "authentication" in error_msg.lower():
                st.info("🔑 **API Key Issue**: Using fallback meal alternatives instead")
            elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
                st.info("📊 **Usage Limit**: Using fallback meal alternatives instead")
            
            return self._fallback_meal_swaps(original_meal)
    
    def get_nutrition_advice(self, user_profile: Dict, current_workout: Dict) -> str:
        """
        Get personalized nutrition advice for today's workout
        
        Args:
            user_profile: User's profile data
            current_workout: Today's workout details
            
        Returns:
            Personalized nutrition advice string
        """
        if not self.is_available():
            return self._fallback_nutrition_advice(user_profile, current_workout)
        
        try:
            workout_focus = current_workout.get('focus', 'General Training')
            exercises = current_workout.get('exercises', [])
            exercise_names = [ex.get('name', '') for ex in exercises[:3]]  # First 3 exercises
            
            prompt = f"""
            Provide personalized nutrition advice for today's workout:
            
            User Profile:
            - Goal: {user_profile.get('goal', 'General Health')}
            - Diet: {user_profile.get('diet', 'No Specific Preference')}
            - Age: {user_profile.get('age', 'N/A')}
            - Fitness Level: {user_profile.get('fitness_level', 'Beginner')}
            
            Today's Workout:
            - Focus: {workout_focus}
            - Key Exercises: {', '.join(exercise_names)}
            
            Provide specific advice for:
            1. Pre-workout nutrition (30-60 minutes before)
            2. Post-workout nutrition (within 30 minutes)
            3. Hydration recommendations
            4. Any special considerations for this workout type
            
            Keep advice practical, specific, and under 200 words.
            """
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            error_msg = str(e)
            st.warning(f"Error getting nutrition advice: {error_msg}")
            
            # Provide specific guidance for common errors
            if "404" in error_msg or "not found" in error_msg.lower():
                st.info("🔄 **Model Issue**: Using fallback nutrition advice instead")
            elif "api key" in error_msg.lower() or "authentication" in error_msg.lower():
                st.info("🔑 **API Key Issue**: Using fallback nutrition advice instead")
            elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
                st.info("📊 **Usage Limit**: Using fallback nutrition advice instead")
            
            return self._fallback_nutrition_advice(user_profile, current_workout)
    
    def _build_nutrition_context(self, user_profile: Dict, workout_plan: Dict) -> str:
        """Build context prompt for meal planning"""
        
        # Extract workout schedule summary
        schedule = workout_plan.get('schedule', {})
        workout_days = []
        rest_days = []
        
        for day, workouts in schedule.items():
            if day == 'Sunday' or any('Recovery' in w.get('focus', '') for w in workouts):
                rest_days.append(day)
            else:
                workout_days.append(day)
        
        context = f"""
        User Profile:
        - Age: {user_profile.get('age', 'N/A')}
        - Gender: {user_profile.get('gender', 'N/A')}
        - Goal: {user_profile.get('goal', 'General Health')}
        - Fitness Level: {user_profile.get('fitness_level', 'Beginner')}
        - Diet Preference: {user_profile.get('diet', 'No Specific Preference')}
        - Cardiac Issues: {user_profile.get('cardiac_issue', False)}
        
        Workout Schedule:
        - Workout Days: {', '.join(workout_days)}
        - Rest Days: {', '.join(rest_days)}
        - Current Plan: {workout_plan.get('plan', 'General Plan')}
        
        Dietary Guidelines:
        - Higher carbs on workout days for energy
        - Adequate protein for recovery (0.8-1g per lb body weight)
        - Healthy fats for hormone production
        - Plenty of vegetables for micronutrients
        - Proper hydration throughout the week
        """
        
        return context
    
    def _fallback_meal_plan(self, user_profile: Dict) -> Dict:
        """Fallback meal plan when Gemini is unavailable"""
        goal = user_profile.get('goal', 'General Health')
        diet = user_profile.get('diet', 'No Specific Preference')
        
        # Enhanced template-based meal plan with goal-specific adjustments
        if goal == 'Muscle Gain':
            base_meals = {
                "breakfast": {"name": "Protein pancakes with banana", "calories": 450, "protein": 25, "carbs": 55, "fat": 15},
                "lunch": {"name": "Chicken and quinoa bowl", "calories": 550, "protein": 40, "carbs": 45, "fat": 20},
                "dinner": {"name": "Lean beef with sweet potato", "calories": 650, "protein": 45, "carbs": 50, "fat": 25},
                "snacks": [{"name": "Protein shake with nuts", "calories": 250, "protein": 20, "carbs": 15, "fat": 12}]
            }
        elif goal == 'Fat Loss':
            base_meals = {
                "breakfast": {"name": "Veggie omelet with toast", "calories": 350, "protein": 20, "carbs": 25, "fat": 18},
                "lunch": {"name": "Grilled chicken salad", "calories": 400, "protein": 35, "carbs": 20, "fat": 20},
                "dinner": {"name": "Baked fish with vegetables", "calories": 450, "protein": 35, "carbs": 25, "fat": 22},
                "snacks": [{"name": "Greek yogurt with berries", "calories": 150, "protein": 15, "carbs": 18, "fat": 3}]
            }
        else:  # General Health, Strength, Endurance
            base_meals = {
                "breakfast": {"name": "Oatmeal with berries and nuts", "calories": 400, "protein": 15, "carbs": 60, "fat": 12},
                "lunch": {"name": "Turkey and avocado wrap", "calories": 500, "protein": 30, "carbs": 45, "fat": 22},
                "dinner": {"name": "Baked salmon with quinoa", "calories": 600, "protein": 40, "carbs": 40, "fat": 30},
                "snacks": [{"name": "Mixed nuts and fruit", "calories": 200, "protein": 8, "carbs": 25, "fat": 12}]
            }
        
        # Adjust for diet preferences
        if 'Vegetarian' in diet or 'Vegan' in diet:
            base_meals["lunch"]["name"] = "Quinoa and black bean salad"
            base_meals["dinner"]["name"] = "Lentil curry with brown rice"
        
        # Create 7-day plan
        meal_plan = {}
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        for day in days:
            meal_plan[day] = base_meals.copy()
        
        return {
            "meal_plan": meal_plan,
            "grocery_list": {
                "proteins": ["chicken breast", "salmon", "eggs", "Greek yogurt"],
                "carbohydrates": ["oats", "quinoa", "brown rice"],
                "vegetables": ["broccoli", "spinach", "bell peppers"],
                "fruits": ["berries", "bananas", "apples"],
                "fats": ["olive oil", "nuts", "avocado"],
                "pantry": ["herbs", "spices", "garlic"]
            },
            "meal_alternatives": {
                "breakfast_options": ["Scrambled eggs with toast", "Smoothie bowl", "Avocado toast"],
                "lunch_options": ["Turkey wrap", "Soup and salad", "Grain bowl"],
                "dinner_options": ["Stir-fry", "Grilled protein with sides", "Pasta with vegetables"],
                "snack_options": ["Nuts and fruit", "Protein shake", "Hummus with vegetables"]
            },
            "nutrition_tips": [
                "Eat protein within 30 minutes after workouts",
                "Stay hydrated throughout the day",
                "Include colorful vegetables in every meal"
            ],
            "generated_at": datetime.now().isoformat(),
            "user_goal": goal,
            "diet_preference": diet,
            "fallback": True
        }
    
    def _fallback_meal_swaps(self, original_meal: str) -> List[str]:
        """Fallback meal alternatives when Gemini is unavailable"""
        common_swaps = {
            "chicken": ["turkey", "fish", "tofu", "beans", "eggs"],
            "rice": ["quinoa", "pasta", "potatoes", "cauliflower rice", "barley"],
            "salad": ["wrap", "soup", "grain bowl", "stir-fry", "sandwich"],
            "oatmeal": ["smoothie", "yogurt parfait", "eggs", "toast", "cereal"]
        }
        
        meal_lower = original_meal.lower()
        for key, alternatives in common_swaps.items():
            if key in meal_lower:
                return alternatives
        
        return ["Similar protein option", "Different preparation style", "Alternative grain/carb", "Vegetable-focused version", "Quick and easy option"]
    
    def _fallback_nutrition_advice(self, user_profile: Dict, current_workout: Dict) -> str:
        """Fallback nutrition advice when Gemini is unavailable"""
        goal = user_profile.get('goal', 'General Health')
        workout_focus = current_workout.get('focus', 'General Training')
        
        advice = f"""
        **Pre-Workout (30-60 minutes before):**
        • Light carbs for energy (banana, oats, or toast)
        • Small amount of protein if it's been 3+ hours since last meal
        • Stay hydrated with water
        
        **Post-Workout (within 30 minutes):**
        • Protein for muscle recovery (20-30g)
        • Carbs to replenish energy stores
        • Continue hydrating
        
        **For {goal} goal:**
        • {"Focus on protein and moderate carbs" if "Muscle" in goal else "Balance all macronutrients"}
        • {"Slight calorie deficit" if "Fat Loss" in goal else "Adequate calories for performance"}
        
        **Today's {workout_focus} focus:**
        • Ensure adequate energy before training
        • Prioritize recovery nutrition after
        """
        
        return advice

# Global client instance
gemini_nutrition_client = GeminiNutritionClient()
