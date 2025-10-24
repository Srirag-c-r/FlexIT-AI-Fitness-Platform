#!/usr/bin/env python3
"""
Test script to verify all imports work correctly
"""

import sys
import traceback

def test_imports():
    """Test all critical imports for FlexIT"""
    
    print("Testing FlexIT imports...")
    
    try:
        # Test core imports
        print("✓ Testing basic imports...")
        import streamlit as st
        import pandas as pd
        import json
        import os
        from PIL import Image
        print("  ✓ Basic imports successful")
        
        # Test model imports
        print("✓ Testing ML model imports...")
        from model import load_model, predict_plan, get_model_accuracy
        print("  ✓ ML model imports successful")
        
        # Test workout generator
        print("✓ Testing workout generator...")
        from workout_generator import generate_workout_schedule, generate_workout_plan
        print("  ✓ Workout generator imports successful")
        
        # Test feedback analyzer (the problematic one)
        print("✓ Testing feedback analyzer...")
        from feedback_analyzer import analyze_feedback
        print("  ✓ Feedback analyzer import successful")
        
        # Test auth system
        print("✓ Testing auth system...")
        from auth import init_db, register_user, login_user
        print("  ✓ Auth system imports successful")
        
        # Test Gemini client
        print("✓ Testing Gemini client...")
        from gemini_client import gemini_nutrition_client
        print("  ✓ Gemini client imports successful")
        
        print("\n🎉 All imports successful! FlexIT should start without import errors.")
        return True
        
    except ImportError as e:
        print(f"\n❌ Import Error: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
