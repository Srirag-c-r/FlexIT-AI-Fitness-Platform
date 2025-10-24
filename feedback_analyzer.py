"""
Advanced AI-Powered Feedback Analysis System for FlexIT
======================================================
Comprehensive NLP analysis using multiple AI models for workout feedback processing.
"""

import time
import re
import streamlit as st
from datetime import datetime
import json

# Try to import model_manager with error handling
try:
    from nlp_models import model_manager
    MODEL_MANAGER_AVAILABLE = True
except ImportError as e:
    st.warning(f"NLP models not available: {str(e)}. Feedback analysis will use basic functionality.")
    model_manager = None
    MODEL_MANAGER_AVAILABLE = False
except Exception as e:
    st.error(f"Error loading NLP models: {str(e)}. Using fallback analysis.")
    model_manager = None
    MODEL_MANAGER_AVAILABLE = False

class AdvancedFeedbackAnalyzer:
    """Advanced feedback analyzer using multiple AI models"""
    
    def __init__(self):
        try:
            self.model_manager = model_manager
            self.model_manager.load_all_models()  # Pre-load models
        except Exception as e:
            st.error(f"Error initializing feedback analyzer: {str(e)}")
            self.model_manager = None
        self.min_feedback_length = 3  # Minimum words (relaxed from 5)
        self.processing_time = 0
    
    def analyze_feedback(self, feedback_text, user_id=None, workout_plan_id=None, feedback_history=None):
        """
        Main entry point for comprehensive feedback analysis
        
        Args:
            feedback_text (str): User's workout feedback
            user_id (int): User ID for database storage
            workout_plan_id (int): Workout plan ID
            feedback_history (list): Previous feedback for pattern analysis
            
        Returns:
            dict: Comprehensive analysis results
        """
        start_time = time.time()
        
        try:
            # Input validation
            if not self._validate_input(feedback_text):
                return self._create_error_response("Invalid input: Feedback too short or empty")
            
            # Preprocess text
            processed_text = self._preprocess_text(feedback_text)
            
            # Run parallel analysis
            with st.spinner("🤖 Analyzing your feedback with AI..."):
                analysis_results = self._run_parallel_analysis(processed_text, feedback_history)
            
            # Calculate overall confidence
            overall_confidence = self._calculate_confidence(analysis_results)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(analysis_results, overall_confidence)
            
            # Calculate processing time
            self.processing_time = time.time() - start_time
            
            # Compile final results
            final_results = {
                'feedback_text': feedback_text,
                'processed_text': processed_text,
                'sentiment': analysis_results['sentiment'],
                'emotion': analysis_results['emotion'],
                'aspects': analysis_results['aspects'],
                'patterns': analysis_results['patterns'],
                'recommendations': recommendations,
                'overall_confidence': overall_confidence,
                'processing_time': self.processing_time,
                'timestamp': datetime.now().isoformat(),
                'analysis_version': '2.0'
            }
            
            return final_results
            
        except Exception as e:
            st.error(f"Analysis error: {str(e)}")
            return self._create_error_response(f"Analysis failed: {str(e)}")
    
    def _validate_input(self, text):
        """Validate input feedback text"""
        if not text or not isinstance(text, str):
            return False
        
        # Check minimum word count
        words = text.strip().split()
        if len(words) < self.min_feedback_length:
            return False
        
        # Check for meaningful content (not just punctuation/numbers)
        meaningful_chars = re.sub(r'[^a-zA-Z\s]', '', text)
        if len(meaningful_chars.strip()) < 5:
            return False
        
        return True
    
    def _preprocess_text(self, text):
        """Clean and prepare text for AI analysis"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Expand common abbreviations
        abbreviations = {
            "didn't": "did not",
            "wasn't": "was not",
            "isn't": "is not",
            "can't": "cannot",
            "won't": "will not",
            "shouldn't": "should not",
            "couldn't": "could not",
            "wouldn't": "would not",
            "it's": "it is",
            "that's": "that is",
            "what's": "what is",
            "here's": "here is",
            "there's": "there is",
            "where's": "where is",
            "how's": "how is",
            "i'm": "i am",
            "you're": "you are",
            "we're": "we are",
            "they're": "they are",
            "i've": "i have",
            "you've": "you have",
            "we've": "we have",
            "they've": "they have",
            "i'll": "i will",
            "you'll": "you will",
            "we'll": "we will",
            "they'll": "they will"
        }
        
        for abbrev, expansion in abbreviations.items():
            text = re.sub(r'\b' + re.escape(abbrev) + r'\b', expansion, text, flags=re.IGNORECASE)
        
        # Normalize workout-specific terms
        workout_normalizations = {
            r'\breps?\b': 'repetitions',
            r'\bsets?\b': 'sets',
            r'\bworkout\b': 'workout',
            r'\bexercise\b': 'exercise',
            r'\bgym\b': 'gym',
            r'\bweight\b': 'weight',
            r'\bcardio\b': 'cardio'
        }
        
        for pattern, replacement in workout_normalizations.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        
        return text
    
    def _run_parallel_analysis(self, text, feedback_history=None):
        """Run all AI models in parallel for comprehensive analysis"""
        results = {}
        
        try:
            # Check if model manager is available
            if not self.model_manager:
                raise Exception("Model manager not initialized")
            
            # Create columns for parallel processing display
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.info("🎭 Sentiment")
                try:
                    results['sentiment'] = self.model_manager.analyze_sentiment(text)
                except Exception as e:
                    st.error(f"Sentiment analysis failed: {str(e)}")
                    results['sentiment'] = {'sentiment': 'NEUTRAL', 'confidence': 0.5}
            
            with col2:
                st.info("😊 Emotions")
                try:
                    results['emotion'] = self.model_manager.detect_emotions(text)
                except Exception as e:
                    st.error(f"Emotion detection failed: {str(e)}")
                    results['emotion'] = {'primary_emotion': 'neutral', 'confidence': 0.5}
            
            with col3:
                st.info("🏋️ Aspects")
                try:
                    results['aspects'] = self.model_manager.classify_aspects(text)
                except Exception as e:
                    st.error(f"Aspect classification failed: {str(e)}")
                    results['aspects'] = {'primary_aspect': 'general', 'confidence': 0.5}
            
            with col4:
                st.info("🔍 Patterns")
                try:
                    results['patterns'] = self.model_manager.find_similar_patterns(text, feedback_history)
                except Exception as e:
                    st.error(f"Pattern analysis failed: {str(e)}")
                    results['patterns'] = {'similarity_score': 0.0, 'patterns': []}
            
            return results
            
        except Exception as e:
            st.error(f"Analysis pipeline failed: {str(e)}")
            # Return fallback results
            return {
                'sentiment': {'sentiment': 'NEUTRAL', 'confidence': 0.5},
                'emotion': {'primary_emotion': 'neutral', 'confidence': 0.5},
                'aspects': {'primary_aspect': 'general', 'confidence': 0.5},
                'patterns': {'similarity_score': 0.0, 'patterns': []}
            }
    
    def _calculate_confidence(self, analysis_results):
        """Calculate overall confidence score based on individual model confidences"""
        confidences = []
        
        # Collect confidence scores
        if 'sentiment' in analysis_results:
            confidences.append(analysis_results['sentiment'].get('confidence', 0))
        
        if 'emotion' in analysis_results:
            confidences.append(analysis_results['emotion'].get('confidence', 0))
        
        if 'aspects' in analysis_results:
            confidences.append(analysis_results['aspects'].get('confidence', 0))
        
        if 'patterns' in analysis_results:
            confidences.append(analysis_results['patterns'].get('similarity_score', 0))
        
        # Calculate weighted average
        if confidences:
            # Weight sentiment and emotion more heavily
            weights = [0.3, 0.3, 0.25, 0.15][:len(confidences)]
            weighted_confidence = sum(c * w for c, w in zip(confidences, weights)) / sum(weights)
            return min(max(weighted_confidence, 0.0), 1.0)
        
        return 0.5  # Default confidence
    
    def _generate_recommendations(self, analysis_results, overall_confidence):
        """Generate actionable workout recommendations based on analysis"""
        recommendations = []
        
        # Sentiment-based recommendations
        sentiment_data = analysis_results.get('sentiment', {})
        sentiment = sentiment_data.get('sentiment', 'NEUTRAL')
        sentiment_confidence = sentiment_data.get('confidence', 0.5)
        
        if sentiment == 'NEGATIVE' and sentiment_confidence > 0.7:
            recommendations.append({
                'type': 'intensity_adjustment',
                'priority': 'high',
                'action': 'Reduce workout intensity by 15-20%',
                'reason': f'Strong negative sentiment detected (confidence: {sentiment_confidence:.1%})',
                'specific_changes': [
                    'Decrease weights by 10-15%',
                    'Reduce sets by 1 for each exercise',
                    'Add 30-60 seconds rest between sets',
                    'Consider shorter workout duration'
                ]
            })
        elif sentiment == 'POSITIVE' and sentiment_confidence > 0.8:
            recommendations.append({
                'type': 'progression',
                'priority': 'medium',
                'action': 'Ready for gradual progression',
                'reason': f'Strong positive sentiment detected (confidence: {sentiment_confidence:.1%})',
                'specific_changes': [
                    'Increase weights by 5-10% next session',
                    'Add 1-2 additional reps per set',
                    'Consider adding new exercise variations',
                    'Maintain current rest periods'
                ]
            })
        
        # Emotion-based recommendations
        emotion_data = analysis_results.get('emotion', {})
        primary_emotion = emotion_data.get('primary_emotion', 'neutral')
        emotion_confidence = emotion_data.get('confidence', 0.5)
        
        emotion_recommendations = {
            'frustration': {
                'type': 'support_adjustment',
                'priority': 'high',
                'action': 'Add guidance and support elements',
                'reason': f'Frustration detected (confidence: {emotion_confidence:.1%})',
                'specific_changes': [
                    'Provide clearer exercise instructions',
                    'Add beginner modifications for difficult exercises',
                    'Include motivational checkpoints',
                    'Consider form-focused sessions'
                ]
            },
            'boredom': {
                'type': 'variety_enhancement',
                'priority': 'medium',
                'action': 'Increase workout variety and engagement',
                'reason': f'Boredom detected (confidence: {emotion_confidence:.1%})',
                'specific_changes': [
                    'Introduce new exercise variations',
                    'Add circuit training elements',
                    'Include music or gamification',
                    'Rotate workout styles weekly'
                ]
            },
            'anxiety': {
                'type': 'confidence_building',
                'priority': 'high',
                'action': 'Focus on confidence and safety',
                'reason': f'Anxiety detected (confidence: {emotion_confidence:.1%})',
                'specific_changes': [
                    'Start with familiar exercises',
                    'Emphasize proper form over intensity',
                    'Provide safety tips and modifications',
                    'Include confidence-building achievements'
                ]
            },
            'joy': {
                'type': 'maintenance',
                'priority': 'low',
                'action': 'Maintain current approach with gradual challenges',
                'reason': f'Joy detected (confidence: {emotion_confidence:.1%})',
                'specific_changes': [
                    'Keep current exercise selection',
                    'Add small progressive challenges',
                    'Maintain workout structure',
                    'Consider sharing achievements'
                ]
            }
        }
        
        if primary_emotion in emotion_recommendations and emotion_confidence > 0.6:
            recommendations.append(emotion_recommendations[primary_emotion])
        
        # Aspect-based recommendations
        aspects_data = analysis_results.get('aspects', {})
        primary_aspect = aspects_data.get('primary_aspect', '')
        aspect_confidence = aspects_data.get('confidence', 0.5)
        
        aspect_recommendations = {
            'exercise difficulty': {
                'type': 'difficulty_adjustment',
                'priority': 'high',
                'action': 'Adjust exercise difficulty level',
                'reason': f'Difficulty concerns identified (confidence: {aspect_confidence:.1%})',
                'specific_changes': [
                    'Review current exercise difficulty',
                    'Provide easier/harder alternatives',
                    'Adjust progression timeline',
                    'Include skill-building exercises'
                ]
            },
            'workout duration': {
                'type': 'time_optimization',
                'priority': 'medium',
                'action': 'Optimize workout duration',
                'reason': f'Duration concerns identified (confidence: {aspect_confidence:.1%})',
                'specific_changes': [
                    'Adjust workout length to preferences',
                    'Create time-efficient exercise combinations',
                    'Offer flexible timing options',
                    'Include quick workout alternatives'
                ]
            },
            'equipment issues': {
                'type': 'equipment_adaptation',
                'priority': 'high',
                'action': 'Address equipment limitations',
                'reason': f'Equipment concerns identified (confidence: {aspect_confidence:.1%})',
                'specific_changes': [
                    'Provide equipment alternatives',
                    'Include bodyweight substitutions',
                    'Suggest household item alternatives',
                    'Create equipment-free workout options'
                ]
            },
            'energy level': {
                'type': 'energy_management',
                'priority': 'medium',
                'action': 'Optimize energy levels during workouts',
                'reason': f'Energy concerns identified (confidence: {aspect_confidence:.1%})',
                'specific_changes': [
                    'Adjust workout timing recommendations',
                    'Include energy-boosting warm-ups',
                    'Provide nutrition timing tips',
                    'Add recovery-focused elements'
                ]
            }
        }
        
        if primary_aspect in aspect_recommendations and aspect_confidence > 0.5:
            recommendations.append(aspect_recommendations[primary_aspect])
        
        # Pattern-based recommendations
        patterns_data = analysis_results.get('patterns', {})
        similarity_score = patterns_data.get('similarity_score', 0)
        patterns = patterns_data.get('patterns', [])
        
        if similarity_score > 0.3 and patterns:
            recommendations.append({
                'type': 'pattern_optimization',
                'priority': 'low',
                'action': 'Address recurring feedback patterns',
                'reason': f'Similar feedback patterns detected (similarity: {similarity_score:.1%})',
                'specific_changes': [
                    f'Focus on {", ".join(patterns)} improvements',
                    'Review historical feedback trends',
                    'Apply successful past adjustments',
                    'Monitor pattern resolution'
                ]
            })
        
        # Ensure we have at least one recommendation
        if not recommendations:
            recommendations.append({
                'type': 'general_improvement',
                'priority': 'medium',
                'action': 'Continue current workout plan with minor adjustments',
                'reason': 'Feedback analysis suggests stable progress',
                'specific_changes': [
                    'Maintain current intensity level',
                    'Monitor progress weekly',
                    'Make small progressive increases',
                    'Focus on consistency'
                ]
            })
        
        return recommendations
    
    def _create_error_response(self, error_message):
        """Create standardized error response"""
        return {
            'error': True,
            'message': error_message,
            'sentiment': {'sentiment': 'NEUTRAL', 'confidence': 0.0},
            'emotion': {'primary_emotion': 'neutral', 'confidence': 0.0},
            'aspects': {'primary_aspect': 'general', 'confidence': 0.0},
            'patterns': {'similarity_score': 0.0, 'patterns': []},
            'recommendations': [{
                'type': 'error_recovery',
                'priority': 'low',
                'action': 'Please provide more detailed feedback',
                'reason': 'Unable to analyze current feedback',
                'specific_changes': [
                    'Write at least 5-10 words',
                    'Mention specific exercises or feelings',
                    'Include details about difficulty or enjoyment',
                    'Describe your energy level or motivation'
                ]
            }],
            'overall_confidence': 0.0,
            'processing_time': 0.0,
            'timestamp': datetime.now().isoformat()
        }
    
    def batch_analyze_feedback(self, feedback_list, user_id=None):
        """Analyze multiple feedback entries for trend analysis"""
        if not feedback_list:
            return []
        
        results = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, feedback in enumerate(feedback_list):
            status_text.text(f"Analyzing feedback {i+1} of {len(feedback_list)}...")
            progress_bar.progress((i + 1) / len(feedback_list))
            
            # Analyze individual feedback
            analysis = self.analyze_feedback(
                feedback.get('text', ''),
                user_id=user_id,
                workout_plan_id=feedback.get('workout_plan_id'),
                feedback_history=[f.get('text', '') for f in feedback_list[:i]]
            )
            
            results.append({
                'feedback_id': feedback.get('id'),
                'date': feedback.get('date'),
                'analysis': analysis
            })
        
        progress_bar.empty()
        status_text.empty()
        
        return results
    
    def get_analysis_summary(self, analysis_results):
        """Generate a human-readable summary of analysis results"""
        if analysis_results.get('error'):
            return analysis_results.get('message', 'Analysis failed')
        
        sentiment = analysis_results.get('sentiment', {}).get('sentiment', 'NEUTRAL')
        emotion = analysis_results.get('emotion', {}).get('primary_emotion', 'neutral')
        aspect = analysis_results.get('aspects', {}).get('primary_aspect', 'general')
        confidence = analysis_results.get('overall_confidence', 0)
        
        summary = f"""
        **Analysis Summary:**
        - **Sentiment**: {sentiment.title()} 
        - **Primary Emotion**: {emotion.title()}
        - **Main Focus**: {aspect.title()}
        - **Confidence**: {confidence:.1%}
        - **Recommendations**: {len(analysis_results.get('recommendations', []))} suggestions generated
        """
        
        return summary.strip()

# Create global analyzer instance
feedback_analyzer = AdvancedFeedbackAnalyzer()

# Legacy function for backward compatibility
def analyze_feedback(feedback_text):
    """Legacy function - redirects to new analyzer"""
    try:
        # Validate input
        if not feedback_text or len(feedback_text.strip()) < 5:
            st.warning("Feedback too short. Please provide more detailed feedback.")
            return {
                'sentiment': {'sentiment': 'NEUTRAL', 'confidence': 0.5},
                'emotion': {'primary_emotion': 'neutral'},
                'recommendations': [{
                    'type': 'general',
                    'priority': 'high',
                    'action': 'Continue with current workout plan',
                    'specific_changes': [
                        'Maintain current intensity',
                        'Keep consistent schedule'
                    ]
                }],
                'error': False
            }
        
        # Check if models are initialized
        if not feedback_analyzer.model_manager:
            st.info("Initializing AI models for feedback analysis...")
            feedback_analyzer.model_manager = model_manager
            
        # Try to load models if not loaded
        if not hasattr(feedback_analyzer.model_manager, 'models_loaded') or not feedback_analyzer.model_manager.models_loaded:
            st.info("Loading AI models for the first time...")
            try:
                feedback_analyzer.model_manager.load_all_models()
            except Exception as model_error:
                st.warning(f"Could not load AI models: {str(model_error)}. Using basic analysis.")
                return {
                    'sentiment': {'sentiment': 'NEUTRAL', 'confidence': 0.5},
                    'emotion': {'primary_emotion': 'neutral'},
                    'recommendations': [{
                        'type': 'general',
                        'priority': 'high',
                        'action': 'Continue with current workout plan',
                        'specific_changes': [
                            'Maintain current intensity',
                            'Keep consistent schedule'
                        ]
                    }],
                    'error': False
                }
            
        result = feedback_analyzer.analyze_feedback(feedback_text)
        
        # Check if result has error
        if result.get('error', False):
            # Ensure message is always present for UI display and propagate error
            message = result.get('message') or 'Feedback analysis failed. Please try again with more detailed feedback.'
            st.warning("Feedback analysis encountered some issues during analysis.")
            legacy_result = {
                'sentiment': result.get('sentiment', {'sentiment': 'NEUTRAL', 'confidence': 0.0}),
                'emotion': result.get('emotion', {'primary_emotion': 'neutral', 'confidence': 0.0}),
                'recommendations': result.get('recommendations', [{
                    'type': 'error_recovery',
                    'priority': 'low',
                    'action': 'Please provide more detailed feedback',
                    'specific_changes': [
                        'Write at least 5-10 words',
                        'Mention specific exercises or feelings',
                        'Include details about difficulty or enjoyment',
                        'Describe your energy level or motivation'
                    ]
                }]),
                'error': True,
                'message': message
            }
            return legacy_result

        # Convert new format to legacy format expected by app.py
        legacy_result = {
            'sentiment': result.get('sentiment', {'sentiment': 'NEUTRAL', 'confidence': 0.5}),
            'emotion': result.get('emotion', {'primary_emotion': 'neutral'}),
            'recommendations': result.get('recommendations', [{
                'type': 'general',
                'priority': 'medium',
                'action': 'Continue with current workout plan',
                'specific_changes': ['Maintain current intensity', 'Keep consistent schedule']
            }]),
            'error': False,
            'message': result.get('message')
        }
        
        return legacy_result
        
    except Exception as e:
        st.error(f"Feedback analysis error: {str(e)}")
        return {
            'sentiment': {'sentiment': 'NEUTRAL', 'confidence': 0.5},
            'emotion': {'primary_emotion': 'neutral'},
            'recommendations': [{
                'type': 'general',
                'priority': 'medium',
                'action': 'Continue with current workout plan',
                'specific_changes': ['Maintain current intensity', 'Keep consistent schedule']
            }],
            'error': True,
            'message': str(e)
        }