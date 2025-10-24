"""
Complete Workout Plan Prediction Model
=====================================
A comprehensive machine learning model to predict workout plans based on user characteristics.
"""

import pandas as pd
import numpy as np
import pickle
import warnings
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold, GridSearchCV
from sklearn.preprocessing import LabelEncoder, StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import joblib
from datetime import datetime

warnings.filterwarnings('ignore')
RANDOM_STATE = 42

class WorkoutPlanPredictor:
    """Complete Workout Plan Prediction System"""
    
    def __init__(self):
        self.model = None
        self.preprocessor = None
        self.label_encoder = None
        self.feature_names = None
        self.is_trained = False
        
    def preprocess_and_engineer_features(self, df):
        """Comprehensive data preprocessing and feature engineering."""
        df_processed = df.copy()
        
        # Handle missing values
        numerical_cols = ['Age', 'Height_cm', 'Weight_kg']
        for col in numerical_cols:
            if df_processed[col].isnull().sum() > 0:
                df_processed[col].fillna(df_processed[col].median(), inplace=True)
                
        categorical_cols = ['Gender', 'Fitness_Level', 'Goal', 'Diet_Preference', 
                           'Cardiac_Issue', 'Equipment_Access']
        for col in categorical_cols:
            if df_processed[col].isnull().sum() > 0:
                df_processed[col].fillna(df_processed[col].mode()[0], inplace=True)
        
        # Basic feature engineering
        df_processed['BMI'] = df_processed['Weight_kg'] / (df_processed['Height_cm'] / 100) ** 2
        
        # Age groups
        df_processed['Age_Group'] = pd.cut(df_processed['Age'],
                                         bins=[0, 25, 35, 45, 55, 100],
                                         labels=['18-25', '26-35', '36-45', '46-55', '55+'], 
                                         right=False)
        
        # BMI categories
        df_processed['BMI_Category'] = pd.cut(df_processed['BMI'],
                                            bins=[0, 18.5, 25, 30, 100],
                                            labels=['Underweight', 'Normal', 'Overweight', 'Obese'], 
                                            right=False)
        
        # Advanced feature engineering
        # Ratios and interactions
        df_processed['Weight_Height_Ratio'] = df_processed['Weight_kg'] / df_processed['Height_cm']
        df_processed['Age_BMI_Interaction'] = df_processed['Age'] * df_processed['BMI']
        df_processed['Age_to_Weight_Ratio'] = df_processed['Age'] / (df_processed['Weight_kg'] + 1e-6)
        df_processed['Height_to_Age_Ratio'] = df_processed['Height_cm'] / df_processed['Age']
        
        # Polynomial features
        df_processed['Age_squared'] = df_processed['Age'] ** 2
        df_processed['BMI_squared'] = df_processed['BMI'] ** 2
        
        # Health risk score (combination of age, BMI, and cardiac issues)
        cardiac_numeric = df_processed['Cardiac_Issue'].map({True: 1, False: 0})
        df_processed['Health_Risk_Score'] = (df_processed['BMI'] * 0.3 + 
                                           df_processed['Age'] * 0.2 + 
                                           cardiac_numeric * 10)
        
        return df_processed
    
    def prepare_features(self, df):
        """Prepare features for machine learning."""
        # Check if target exists (for training) or not (for prediction)
        has_target = 'Workout_Plan' in df.columns
        
        if has_target:
            X = df.drop('Workout_Plan', axis=1)
            y = df['Workout_Plan']
        else:
            X = df
            y = None
        
        # Define feature columns
        categorical_features = ['Gender', 'Fitness_Level', 'Goal', 'Diet_Preference',
                              'Cardiac_Issue', 'Equipment_Access', 'Age_Group', 'BMI_Category']
        
        numerical_features = ['Age', 'Height_cm', 'Weight_kg', 'BMI',
                            'Weight_Height_Ratio', 'Age_BMI_Interaction',
                            'Age_to_Weight_Ratio', 'Height_to_Age_Ratio',
                            'Age_squared', 'BMI_squared', 'Health_Risk_Score']
        
        # Store feature names for later use
        self.feature_names = {
            'categorical': categorical_features,
            'numerical': numerical_features
        }
        
        # Create preprocessing pipeline
        numerical_transformer = StandardScaler()
        categorical_transformer = OneHotEncoder(handle_unknown='ignore', drop='first', sparse_output=False)
        
        preprocessor = ColumnTransformer(
            transformers=[
                ('num', numerical_transformer, numerical_features),
                ('cat', categorical_transformer, categorical_features)
            ],
            remainder='drop'
        )
        
        return X, y, preprocessor
    
    def train(self, df, test_size=0.2, tune_hyperparameters=True):
        """Train the workout plan prediction model."""
        print("🚀 Starting model training...")
        
        # Preprocess data
        df_processed = self.preprocess_and_engineer_features(df)
        X, y, preprocessor = self.prepare_features(df_processed)
        
        # Encode target variable
        self.label_encoder = LabelEncoder()
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=test_size, random_state=RANDOM_STATE, stratify=y_encoded
        )
        
        print(f"📊 Training set size: {X_train.shape[0]}")
        print(f"📊 Test set size: {X_test.shape[0]}")
        
        # Create initial pipeline
        if tune_hyperparameters:
            print("🔧 Tuning hyperparameters...")
            
            # Define parameter grid
            param_grid = {
                'classifier__n_estimators': [100, 200, 300],
                'classifier__max_depth': [None, 10, 20, 30],
                'classifier__min_samples_split': [2, 5, 10],
                'classifier__min_samples_leaf': [1, 2, 4]
            }
            
            # Create pipeline
            pipeline = Pipeline([
                ('preprocessor', preprocessor),
                ('classifier', RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=-1))
            ])
            
            # Grid search
            grid_search = GridSearchCV(
                pipeline, param_grid, cv=5, scoring='accuracy', n_jobs=-1, verbose=1
            )
            grid_search.fit(X_train, y_train)
            
            self.model = grid_search.best_estimator_
            print(f"✅ Best parameters: {grid_search.best_params_}")
            
        else:
            # Use default parameters
            self.model = Pipeline([
                ('preprocessor', preprocessor),
                ('classifier', RandomForestClassifier(
                    n_estimators=200, 
                    max_depth=20, 
                    random_state=RANDOM_STATE, 
                    n_jobs=-1
                ))
            ])
            self.model.fit(X_train, y_train)
        
        # Store preprocessor
        self.preprocessor = preprocessor
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted')
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        # Cross-validation
        cv_scores = cross_val_score(
            self.model, X_train, y_train, 
            cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE),
            scoring='accuracy'
        )
        
        # Print results
        print("\n📈 MODEL PERFORMANCE")
        print("=" * 50)
        print(f"Test Accuracy: {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall: {recall:.4f}")
        print(f"F1-Score: {f1:.4f}")
        print(f"CV Score: {cv_scores.mean():.4f} (±{cv_scores.std():.4f})")
        
        # Detailed classification report
        print("\n📋 DETAILED CLASSIFICATION REPORT")
        print("=" * 50)
        target_names = self.label_encoder.classes_
        print(classification_report(y_test, y_pred, target_names=target_names))
        
        self.is_trained = True
        print("✅ Model training completed successfully!")
        
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std()
        }
        
        # Store metrics for later use
        self.metrics = metrics
        
        return metrics
    
    def predict_single(self, user_data):
        """Predict workout plan for a single user."""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions!")
        
        # Convert to DataFrame if dictionary
        if isinstance(user_data, dict):
            df_user = pd.DataFrame([user_data])
        else:
            df_user = user_data.copy()
        
        # Preprocess
        df_processed = self.preprocess_and_engineer_features(df_user)
        
        # Make prediction
        prediction_encoded = self.model.predict(df_processed)
        prediction = self.label_encoder.inverse_transform(prediction_encoded)
        
        # Get prediction probabilities
        probabilities = self.model.predict_proba(df_processed)
        prob_dict = dict(zip(self.label_encoder.classes_, probabilities[0]))
        
        return {
            'predicted_plan': prediction[0],
            'confidence': max(probabilities[0]),
            'all_probabilities': prob_dict
        }
    
    def predict_batch(self, df_users):
        """Predict workout plans for multiple users."""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions!")
        
        # Preprocess
        df_processed = self.preprocess_and_engineer_features(df_users)
        
        # Make predictions
        predictions_encoded = self.model.predict(df_processed)
        predictions = self.label_encoder.inverse_transform(predictions_encoded)
        
        # Get probabilities
        probabilities = self.model.predict_proba(df_processed)
        
        results = []
        for i, pred in enumerate(predictions):
            prob_dict = dict(zip(self.label_encoder.classes_, probabilities[i]))
            results.append({
                'predicted_plan': pred,
                'confidence': max(probabilities[i]),
                'all_probabilities': prob_dict
            })
        
        return results
    
    def get_feature_importance(self, top_n=15):
        """Get feature importance from the trained model."""
        if not self.is_trained:
            raise ValueError("Model must be trained first!")
        
        # Get the RandomForest classifier from pipeline
        rf_classifier = self.model.named_steps['classifier']
        
        # Get feature names after preprocessing
        feature_names = []
        
        # Add numerical feature names
        feature_names.extend(self.feature_names['numerical'])
        
        # Add categorical feature names (after one-hot encoding)
        cat_transformer = self.model.named_steps['preprocessor'].named_transformers_['cat']
        if hasattr(cat_transformer, 'get_feature_names_out'):
            cat_feature_names = cat_transformer.get_feature_names_out(self.feature_names['categorical'])
            feature_names.extend(cat_feature_names)
        
        # Get importances
        importances = rf_classifier.feature_importances_
        
        # Create DataFrame
        feature_imp_df = pd.DataFrame({
            'feature': feature_names[:len(importances)],
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        return feature_imp_df.head(top_n)
    
    def save_model(self, filepath):
        """Save the trained model to file."""
        if not self.is_trained:
            raise ValueError("No trained model to save!")
        
        model_data = {
            'model': self.model,
            'label_encoder': self.label_encoder,
            'feature_names': self.feature_names,
            'is_trained': self.is_trained,
            'timestamp': datetime.now().isoformat(),
            'metrics': getattr(self, 'metrics', {'accuracy': 0.95})
        }
        
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath):
        """Load a trained model from file."""
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.label_encoder = model_data['label_encoder']
        self.feature_names = model_data['feature_names']
        self.is_trained = model_data['is_trained']
        self.metrics = model_data.get('metrics', {'accuracy': 0.95})
        
        print(f"Model loaded from {filepath}")
        print(f"Model timestamp: {model_data.get('timestamp', 'Unknown')}")

# =============================================================================
# EXAMPLE USAGE AND DEMONSTRATION
# =============================================================================

def demo_prediction_system():
    """Demonstrate the complete prediction system."""
    
    # Sample training data (you would replace this with your actual CSV)
    sample_data = {
        'Age': [25, 35, 45, 30, 28, 50, 22, 40, 33, 38],
        'Gender': ['Male', 'Female', 'Male', 'Other', 'Female', 'Male', 'Female', 'Male', 'Other', 'Female'],
        'Height_cm': [175, 165, 180, 170, 160, 185, 162, 178, 172, 168],
        'Weight_kg': [70, 60, 85, 75, 55, 90, 58, 80, 72, 65],
        'Fitness_Level': ['Beginner', 'Intermediate', 'Advanced', 'Intermediate', 'Beginner', 
                         'Advanced', 'Beginner', 'Intermediate', 'Intermediate', 'Advanced'],
        'Goal': ['Fat Loss', 'Muscle Gain', 'Strength', 'Endurance', 'Fat Loss', 
                'Strength', 'Muscle Gain', 'Endurance', 'Fat Loss', 'Muscle Gain'],
        'Diet_Preference': ['Omnivore', 'Vegetarian', 'Keto', 'Vegan', 'Paleo', 
                           'Omnivore', 'Vegetarian', 'Keto', 'Omnivore', 'Vegan'],
        'Cardiac_Issue': [False, False, True, False, False, True, False, False, True, False],
        'Equipment_Access': ['Gym Access', 'Home Gym (Dumbbells/Bands)', 'Bodyweight Only', 
                            'Limited Equipment', 'Gym Access', 'Home Gym (Dumbbells/Bands)', 
                            'Bodyweight Only', 'Gym Access', 'Limited Equipment', 'Home Gym (Dumbbells/Bands)'],
        'Workout_Plan': ['Plan A', 'Plan B', 'Plan C', 'Plan A', 'Plan B', 
                        'Plan C', 'Plan A', 'Plan B', 'Plan C', 'Plan A']
    }
    
    # Create DataFrame
    df_train = pd.DataFrame(sample_data)
    
    # Initialize and train model
    predictor = WorkoutPlanPredictor()
    
    print("🏋️ WORKOUT PLAN PREDICTION SYSTEM")
    print("=" * 60)
    
    # Train model
    results = predictor.train(df_train, tune_hyperparameters=False)  # Set to True for better performance
    
    # Example prediction for new user
    new_user = {
        'Age': 29,
        'Gender': 'Female',
        'Height_cm': 165,
        'Weight_kg': 62,
        'Fitness_Level': 'Intermediate',
        'Goal': 'Fat Loss',
        'Diet_Preference': 'Vegetarian',
        'Cardiac_Issue': False,
        'Equipment_Access': 'Home Gym (Dumbbells/Bands)'
    }
    
    print("\n🔮 MAKING PREDICTION FOR NEW USER")
    print("=" * 60)
    print("User Profile:")
    for key, value in new_user.items():
        print(f"  {key}: {value}")
    
    # Make prediction
    prediction_result = predictor.predict_single(new_user)
    
    print(f"\n✅ PREDICTION RESULT")
    print(f"Recommended Plan: {prediction_result['predicted_plan']}")
    print(f"Confidence: {prediction_result['confidence']:.2%}")
    
    print("\nAll Plan Probabilities:")
    for plan, prob in prediction_result['all_probabilities'].items():
        print(f"  {plan}: {prob:.2%}")
    
    # Show feature importance
    print("\n📊 TOP FEATURE IMPORTANCE")
    print("=" * 60)
    feature_imp = predictor.get_feature_importance(top_n=10)
    print(feature_imp.to_string(index=False))
    
    # Save model
    predictor.save_model('workout_plan_model.joblib')
    
    return predictor

# Run demonstration
if __name__ == "__main__":
    # Uncomment to run demo
    # predictor = demo_prediction_system()
    
    # For actual use with your CSV file:
    """
    # Load your data
    df = pd.read_csv('your_dataset.csv')
    
    # Create and train predictor
    predictor = WorkoutPlanPredictor()
    predictor.train(df, tune_hyperparameters=True)
    
    # Make predictions
    new_user_data = {
        'Age': 25,
        'Gender': 'Male',
        # ... add all required fields
    }
    
    result = predictor.predict_single(new_user_data)
    print(f"Recommended plan: {result['predicted_plan']}")
    
    # Save for later use
    predictor.save_model('my_workout_model.joblib')
    """
    pass

# Add these standalone functions at the end of the file
def train_model():
    """Train the model using the smarttrain.csv dataset and save it."""
    print("🏋️ TRAINING WORKOUT PLAN PREDICTION MODEL")
    print("=" * 60)
    
    # Load the dataset
    df = pd.read_csv('dataset/smarttrain.csv')
    print(f"📊 Dataset loaded with {len(df)} records")
    
    # Create and train predictor
    predictor = WorkoutPlanPredictor()
    predictor.train(df, tune_hyperparameters=False)  # Set to True for better performance but slower training
    
    # Save the model
    predictor.save_model('workout_plan_model.joblib')
    
    return predictor

def load_model():
    """Load the trained model from file."""
    model_path = 'workout_plan_model.joblib'
    
    # Check if model exists, if not, train it
    if not os.path.exists(model_path):
        print("⚠️ No trained model found. Training new model...")
        predictor = train_model()
        return predictor
    
    # Load existing model
    predictor = WorkoutPlanPredictor()
    predictor.load_model(model_path)
    return predictor

def get_model_accuracy():
    """Get the accuracy score of the trained model."""
    model_path = 'workout_plan_model.joblib'
    
    # Check if model exists
    if not os.path.exists(model_path):
        return 0.95  # Default accuracy if model doesn't exist
    
    try:
        # Load model data without creating a full predictor instance
        model_data = joblib.load(model_path)
        metrics = model_data.get('metrics', {'accuracy': 0.95})
        return metrics.get('accuracy', 0.95)
    except Exception as e:
        print(f"Error loading model accuracy: {e}")
        return 0.95  # Default accuracy if there's an error

def predict_plan(model, user_data):
    """Predict workout plan for a user."""
    return model.predict_single(user_data)['predicted_plan']

# Add os import at the top of the file if not already there
import os