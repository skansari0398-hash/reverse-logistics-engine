from fastapi import FastAPI
from pydantic import BaseModel
import pickle
import pandas as pd
import numpy as np

# 1. Initialize the FastAPI App
app = FastAPI(title="Reverse Logistics Pricing Engine")

# 2. Load our frozen ML Model and Column Names
with open('logistic_model.pkl', 'rb') as model_file:
    model = pickle.load(model_file)

with open('model_columns.pkl', 'rb') as cols_file:
    model_columns = pickle.load(cols_file)

# 3. Define the expected incoming JSON data format
class ReturnRequest(BaseModel):
    item_value_inr: float
    weight_kg: float
    distance_km: float
    weather: str        # 'Clear', 'Rain', or 'Storm'
    congestion: str     # 'Low', 'Moderate', or 'High'

# 4. Create the API Endpoint
@app.post("/calculate-return")
def calculate_return_action(request: ReturnRequest):
    # Step A: Convert incoming JSON into a pandas DataFrame (just like our notebook)
    input_data = pd.DataFrame([{
        'Weight_kg': request.weight_kg,
        'Distance_km': request.distance_km,
        'Weather': request.weather,
        'Congestion': request.congestion
    }])

    # Step B: One-Hot Encode the text (Weather/Congestion) just like training
    input_processed = pd.get_dummies(input_data)

    # Step C: Align the new data to exactly match the columns the model was trained on
    # This prevents errors if an incoming request only has 'Clear' weather and no 'Storm'
    input_aligned = input_processed.reindex(columns=model_columns, fill_value=0)

    # Step D: Make the prediction!
    predicted_cost = model.predict(input_aligned)[0]
    
    # Step E: Apply the Business Logic (The Intelligence)
    # If shipping costs more than 30% of the item's value, it's not worth returning
    threshold = request.item_value_inr * 0.30
    
    if predicted_cost > threshold:
        action = "Issue Refund & Tell Customer to Keep Item"
    else:
        action = "Approve Return & Generate Shipping Label"

    # Step F: Send the final JSON response back to the user
    return {
        "predicted_shipping_cost_inr": round(predicted_cost, 2),
        "maximum_allowed_cost_inr": round(threshold, 2),
        "recommended_action": action
    }