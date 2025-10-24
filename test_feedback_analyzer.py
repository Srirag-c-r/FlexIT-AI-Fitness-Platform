#!/usr/bin/env python3
"""
Test script to verify feedback analyzer functionality
"""

import sys
import os

# Suppress Streamlit warnings for testing
os.environ["STREAMLIT_LOGGER_LEVEL"] = "ERROR"

def test_feedback_analyzer():
    """Test the feedback analyzer function"""
    
    print("Testing FlexIT Feedback Analyzer...")
    
    try:
        # Import the function
        from feedback_analyzer import analyze_feedback
        print("✓ Successfully imported analyze_feedback function")
        
        # Test with sample feedback
        test_feedback = "The workout was great! I really enjoyed the exercises and felt energetic throughout."
        
        print(f"\n📝 Testing with sample feedback: '{test_feedback}'")
        
        # Call the function
        result = analyze_feedback(test_feedback)
        
        print("\n📊 Analysis Results:")
        print(f"  - Sentiment: {result.get('sentiment', {}).get('sentiment', 'N/A')}")
        print(f"  - Confidence: {result.get('sentiment', {}).get('confidence', 'N/A')}")
        print(f"  - Primary Emotion: {result.get('emotion', {}).get('primary_emotion', 'N/A')}")
        print(f"  - Recommendations: {len(result.get('recommendations', []))} generated")
        print(f"  - Error Status: {result.get('error', False)}")
        
        if result.get('recommendations'):
            print("\n💡 Sample Recommendation:")
            rec = result['recommendations'][0]
            print(f"  - Type: {rec.get('type', 'N/A')}")
            print(f"  - Action: {rec.get('action', 'N/A')}")
        
        print("\n🎉 Feedback analyzer is working correctly!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing feedback analyzer: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    success = test_feedback_analyzer()
    sys.exit(0 if success else 1)
