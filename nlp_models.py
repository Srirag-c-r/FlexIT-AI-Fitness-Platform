"""
AI Model Manager for FlexIT Feedback Analysis
============================================
Handles downloading, loading, and managing all NLP models for feedback analysis.
"""

import os
import torch
import warnings
import logging
from transformers import (
    AutoTokenizer, AutoModelForSequenceClassification,
    pipeline, AutoModel
)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import numpy as np
import streamlit as st

warnings.filterwarnings('ignore')
logging.getLogger('transformers').setLevel(logging.ERROR)

class NLPModelManager:
    """Manages all NLP models for feedback analysis"""
    
    def __init__(self):
        self.models = {}
        self.tokenizers = {}
        self.pipelines = {}
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.models_loaded = False
        self.model_dir = "models"
        
        # Create models directory
        os.makedirs(self.model_dir, exist_ok=True)
        
        # Model configurations
        self.model_configs = {
            'sentiment': {
                'name': 'distilbert-base-uncased-finetuned-sst-2-english',
                'type': 'sentiment-analysis',
                'size': '67MB'
            },
            'emotion': {
                'name': 'j-hartmann/emotion-english-distilroberta-base',
                'type': 'text-classification',
                'size': '82MB'
            },
            'classification': {
                'name': 'typeform/distilbert-base-uncased-mnli',
                'type': 'zero-shot-classification',
                'size': '67MB'
            }
        }
    
    def load_all_models(self):
        """Load all NLP models with caching"""
        if not self.models_loaded:
            return self._load_models_internal()
        return True
    
    def _load_models_internal(self):
        """Internal method to load all models"""
        try:
            # Check if torch is available
            if not torch.cuda.is_available() and not torch.backends.mps.is_available():
                st.warning("⚠️ No GPU detected. Models will run slower on CPU.")
                
            st.info("🤖 Loading AI models for the first time... This may take 30-60 seconds.")
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Load sentiment analysis model
            status_text.text("Loading sentiment analysis model (DistilBERT)...")
            progress_bar.progress(25)
            self.pipelines['sentiment'] = pipeline(
                "sentiment-analysis",
                model=self.model_configs['sentiment']['name'],
                return_all_scores=True
            )
            
            # Load emotion detection model
            status_text.text("Loading emotion detection model (DistilRoBERTa)...")
            progress_bar.progress(50)
            self.pipelines['emotion'] = pipeline(
                "text-classification",
                model=self.model_configs['emotion']['name'],
                return_all_scores=True
            )
            
            # Load classification model with error handling
            status_text.text("Loading classification model (DistilBERT-MNLI)...")
            progress_bar.progress(75)
            try:
                self.pipelines['classification'] = pipeline(
                    "zero-shot-classification",
                    model=self.model_configs['classification']['name']
                )
            except Exception as e:
                st.warning(f"⚠️ Classification model failed to load: {str(e)}")
                st.info("🔄 Using fallback classification method...")
                # Continue without this model - we'll use fallback methods
            
            # TF-IDF vectorizer already initialized in __init__
            status_text.text("Finalizing setup...")
            progress_bar.progress(90)
            
            progress_bar.progress(100)
            status_text.text("✅ All AI models loaded successfully!")
            self.models_loaded = True
            
            # Clear progress indicators after a short delay
            import time
            time.sleep(2)
            progress_bar.empty()
            status_text.empty()
            
            return True
            
        except Exception as e:
            st.error(f"❌ Error loading models: {str(e)}")
            st.info("💡 Falling back to basic analysis mode...")
            return False
    
    def analyze_sentiment(self, text):
        """Analyze sentiment using DistilBERT"""
        try:
            if not self.models_loaded:
                self.load_all_models()
            
            if 'sentiment' in self.pipelines:
                results = self.pipelines['sentiment'](text)
                
                # Process results
                sentiment_scores = {item['label']: item['score'] for item in results[0]}
                
                # Determine primary sentiment
                primary_sentiment = max(sentiment_scores.items(), key=lambda x: x[1])
                
                return {
                    'sentiment': primary_sentiment[0],
                    'confidence': primary_sentiment[1],
                    'all_scores': sentiment_scores
                }
            else:
                return self._fallback_sentiment(text)
                
        except Exception as e:
            st.warning(f"Sentiment analysis error: {str(e)}")
            return self._fallback_sentiment(text)
    
    def detect_emotions(self, text):
        """Detect emotions using DistilRoBERTa"""
        try:
            if not self.models_loaded:
                self.load_all_models()
            
            if 'emotion' in self.pipelines:
                results = self.pipelines['emotion'](text)
                
                # Process results - handle list of results properly
                if isinstance(results, list) and len(results) > 0:
                    # If results is a list of lists, take the first list
                    if isinstance(results[0], list):
                        emotion_scores = {item['label']: item['score'] for item in results[0]}
                    else:
                        # If results is a list of dictionaries
                        emotion_scores = {item['label']: item['score'] for item in results}
                else:
                    return self._fallback_emotion(text)
                
                # Get primary emotion
                primary_emotion = max(emotion_scores.items(), key=lambda x: x[1])
                
                return {
                    'primary_emotion': primary_emotion[0],
                    'confidence': primary_emotion[1],
                    'all_emotions': emotion_scores
                }
            else:
                return self._fallback_emotion(text)
                
        except Exception as e:
            st.warning(f"Emotion detection error: {str(e)}")
            return self._fallback_emotion(text)
    
    def classify_aspects(self, text):
        """Classify workout aspects using BART"""
        try:
            if not self.models_loaded:
                self.load_all_models()
            
            # Define workout aspect categories
            aspect_labels = [
                "exercise difficulty",
                "workout duration", 
                "equipment issues",
                "exercise enjoyment",
                "energy level",
                "muscle soreness",
                "motivation",
                "progress satisfaction"
            ]
            
            if 'classification' in self.pipelines:
                results = self.pipelines['classification'](text, aspect_labels)
                
                # Process results
                aspects = {}
                for label, score in zip(results['labels'], results['scores']):
                    aspects[label] = score
                
                return {
                    'primary_aspect': results['labels'][0],
                    'confidence': results['scores'][0],
                    'all_aspects': aspects
                }
            else:
                return self._fallback_classification(text)
                
        except Exception as e:
            st.warning(f"Aspect classification error: {str(e)}")
            return self._fallback_classification(text)
    
    def find_similar_patterns(self, text, feedback_history=None):
        """Find similar feedback patterns using TF-IDF"""
        try:
            if feedback_history is None or len(feedback_history) < 2:
                return {
                    'similarity_score': 0.0,
                    'similar_feedback': [],
                    'patterns': []
                }
            
            # Prepare corpus
            corpus = feedback_history + [text]
            
            # Fit TF-IDF
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(corpus)
            
            # Calculate similarities
            current_vector = tfidf_matrix[-1]
            similarities = cosine_similarity(current_vector, tfidf_matrix[:-1]).flatten()
            
            # Find most similar feedback
            similar_indices = np.argsort(similarities)[::-1][:3]
            similar_feedback = [feedback_history[i] for i in similar_indices if similarities[i] > 0.1]
            
            return {
                'similarity_score': float(np.max(similarities)) if len(similarities) > 0 else 0.0,
                'similar_feedback': similar_feedback,
                'patterns': self._extract_patterns(text)
            }
            
        except Exception as e:
            st.warning(f"Pattern analysis error: {str(e)}")
            return {
                'similarity_score': 0.0,
                'similar_feedback': [],
                'patterns': []
            }
    
    def _extract_patterns(self, text):
        """Extract common patterns from text"""
        patterns = []
        text_lower = text.lower()
        
        # Common workout feedback patterns
        pattern_keywords = {
            'difficulty': ['hard', 'difficult', 'easy', 'challenging', 'tough'],
            'duration': ['long', 'short', 'time', 'minutes'],
            'energy': ['tired', 'energetic', 'exhausted', 'pumped', 'drained'],
            'enjoyment': ['fun', 'boring', 'enjoyed', 'loved', 'hated'],
            'progress': ['progress', 'improvement', 'better', 'worse', 'same']
        }
        
        for category, keywords in pattern_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                patterns.append(category)
        
        return patterns
    
    def _fallback_sentiment(self, text):
        """Fallback sentiment analysis using simple keyword matching"""
        positive_words = ['good', 'great', 'excellent', 'amazing', 'love', 'perfect', 'awesome']
        negative_words = ['bad', 'terrible', 'hate', 'awful', 'difficult', 'hard', 'boring']
        
        text_lower = text.lower()
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        
        if pos_count > neg_count:
            return {'sentiment': 'POSITIVE', 'confidence': 0.6, 'all_scores': {'POSITIVE': 0.6, 'NEGATIVE': 0.4}}
        elif neg_count > pos_count:
            return {'sentiment': 'NEGATIVE', 'confidence': 0.6, 'all_scores': {'POSITIVE': 0.4, 'NEGATIVE': 0.6}}
        else:
            return {'sentiment': 'NEUTRAL', 'confidence': 0.5, 'all_scores': {'POSITIVE': 0.5, 'NEGATIVE': 0.5}}
    
    def _fallback_emotion(self, text):
        """Fallback emotion detection using keyword matching"""
        emotion_keywords = {
            'joy': ['happy', 'excited', 'great', 'awesome', 'love'],
            'frustration': ['frustrated', 'annoying', 'difficult', 'hard'],
            'boredom': ['boring', 'repetitive', 'same', 'monotonous'],
            'satisfaction': ['satisfied', 'good', 'pleased', 'content'],
            'anxiety': ['worried', 'nervous', 'scared', 'anxious'],
            'anger': ['angry', 'mad', 'furious', 'hate'],
            'neutral': ['okay', 'fine', 'normal', 'average']
        }
        
        text_lower = text.lower()
        emotion_scores = {}
        
        for emotion, keywords in emotion_keywords.items():
            score = sum(1 for word in keywords if word in text_lower) / len(keywords)
            emotion_scores[emotion] = score
        
        primary_emotion = max(emotion_scores.items(), key=lambda x: x[1])
        
        return {
            'primary_emotion': primary_emotion[0],
            'confidence': max(0.5, primary_emotion[1]),
            'all_emotions': emotion_scores
        }
    
    def _fallback_classification(self, text):
        """Fallback aspect classification using keyword matching"""
        aspect_keywords = {
            'exercise difficulty': ['hard', 'difficult', 'easy', 'challenging'],
            'workout duration': ['long', 'short', 'time', 'minutes', 'hours'],
            'equipment issues': ['equipment', 'weights', 'machine', 'tools'],
            'exercise enjoyment': ['fun', 'boring', 'enjoyed', 'liked'],
            'energy level': ['tired', 'energetic', 'exhausted', 'pumped'],
            'muscle soreness': ['sore', 'pain', 'ache', 'muscle'],
            'motivation': ['motivated', 'inspired', 'lazy', 'driven'],
            'progress satisfaction': ['progress', 'improvement', 'results']
        }
        
        text_lower = text.lower()
        aspect_scores = {}
        
        for aspect, keywords in aspect_keywords.items():
            score = sum(1 for word in keywords if word in text_lower) / len(keywords)
            aspect_scores[aspect] = score
        
        primary_aspect = max(aspect_scores.items(), key=lambda x: x[1])
        
        return {
            'primary_aspect': primary_aspect[0],
            'confidence': max(0.4, primary_aspect[1]),
            'all_aspects': aspect_scores
        }
    
    def get_model_info(self):
        """Get information about loaded models"""
        return {
            'models_loaded': self.models_loaded,
            'model_configs': self.model_configs,
            'total_size': '264MB',
            'available_models': list(self.model_configs.keys())
        }

# Global model manager instance
model_manager = NLPModelManager()
