import os
import sys
sys.path.append('.')

from gemini_client import gemini_nutrition_client

def test_gemini_connection():
    """Test if Gemini API key is working"""
    
    print("🔍 Testing Gemini API Connection...")
    print("=" * 50)
    
    # Check if API key is available
    if gemini_nutrition_client.api_key:
        print("✅ API Key found in environment")
        print(f"   Key starts with: {gemini_nutrition_client.api_key[:10]}...")
    else:
        print("❌ No API key found")
        print("   Make sure you set: set GOOGLE_API_KEY=your-key-here")
        return False
    
    # Check if client is available
    if gemini_nutrition_client.is_available():
        print("✅ Gemini client initialized successfully")
    else:
        print("❌ Gemini client failed to initialize")
        return False
    
    # Test a simple request
    print("\n🧪 Testing simple nutrition advice...")
    try:
        test_profile = {
            'goal': 'Fat Loss',
            'diet': 'No Specific Preference',
            'age': 25,
            'fitness_level': 'Intermediate'
        }
        
        test_workout = {
            'focus': 'Upper Body Strength',
            'exercises': [{'name': 'Push-ups'}, {'name': 'Pull-ups'}]
        }
        
        advice = gemini_nutrition_client.get_nutrition_advice(test_profile, test_workout)
        
        if advice and len(advice) > 50:
            print("✅ Nutrition advice generated successfully!")
            print(f"   Sample: {advice[:100]}...")
            return True
        else:
            print("❌ Failed to generate nutrition advice")
            return False
            
    except Exception as e:
        print(f"❌ Error testing API: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_gemini_connection()
    
    if success:
        print("\n🎉 SUCCESS! Your Gemini API is working correctly.")
        print("   You can now use the nutrition features in FlexIT!")
    else:
        print("\n💡 TROUBLESHOOTING:")
        print("   1. Make sure you set the environment variable correctly:")
        print("      set GOOGLE_API_KEY=your-actual-api-key")
        print("   2. Restart your terminal/command prompt")
        print("   3. Check your API key at: https://aistudio.google.com/")
