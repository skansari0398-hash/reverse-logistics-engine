import streamlit as st
import requests

# 1. Setup the Page
st.set_page_config(page_title="Reverse Logistics Engine", layout="centered")
st.title("📦 Reverse Logistics Pricing Engine")
st.write("Calculate the optimal financial routing for e-commerce returns.")

# 2. Build the Input Form using Columns
col1, col2 = st.columns(2)

with col1:
    item_value = st.number_input("Item Value (INR)", min_value=0.0, value=2500.0)
    weight = st.number_input("Weight (kg)", min_value=0.1, value=8.5)
    distance = st.number_input("Distance to Warehouse (km)", min_value=1.0, value=650.0)

with col2:
    weather = st.selectbox("Weather Condition", ["Clear", "Rain", "Storm"])
    congestion = st.selectbox("Traffic Congestion", ["Low", "Moderate", "High"])

# 3. The Submit Button
if st.button("Calculate Return Strategy", type="primary"):
    
    # Pack the user inputs into JSON
    payload = {
        "item_value_inr": item_value,
        "weight_kg": weight,
        "distance_km": distance,
        "weather": weather,
        "congestion": congestion
    }

    # 4. Talk to our FastAPI Backend
    try:
        # We send the data to the exact URL we tested earlier
        response = requests.post("https://reverse-logistics-engine.onrender.com/calculate-return", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            
            st.divider()
            st.subheader("🧠 Engine Decision")
            
            # Display the decision with color coding
            action = result["recommended_action"]
            if "Refund" in action:
                st.error(f"🛑 {action}")
            else:
                st.success(f"✅ {action}")
                
            # Show the math
            st.metric(label="Predicted Shipping Cost", value=f"₹{result['predicted_shipping_cost_inr']}")
            st.caption(f"Maximum Allowed Return Cost (30% of value): ₹{result['maximum_allowed_cost_inr']}")
            
        else:
            st.warning("Backend API rejected the data. Check your inputs.")
            
    except requests.exceptions.ConnectionError:
        st.error("🚨 Connection Error: Is your FastAPI server still running in the other terminal?")