import os
from model import train_model

def main():
    print("Starting model training process...")
    
    # Check if dataset exists
    if not os.path.exists('dataset/smarttrain.csv'):
        print("Error: dataset/smarttrain.csv not found!")
        return
    
    # Train the model
    predictor = train_model()
    print("Model training completed and saved to workout_plan_model.joblib")

if __name__ == "__main__":
    main()