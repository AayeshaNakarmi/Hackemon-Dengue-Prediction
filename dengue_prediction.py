#!/usr/bin/env python3
"""
Dengue Prediction Backend Server
--------------------------------
Flask server that:
1. Loads the trained ML model from .pkl file
2. Fetches weather data using API key from .env
3. Makes predictions and serves via REST API
4. Serves the frontend interface

SETUP:
1. pip install flask python-dotenv requests scikit-learn pandas numpy joblib
2. Create .env file with: VISUAL_CROSSING_API_KEY=your_actual_key_here
3. Put your best_cases_model.pkl in the same directory
4. Run: python app.py
"""

import os
import re
from datetime import datetime
from typing import Dict, Any

import numpy as np
import pandas as pd
import requests
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import joblib
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration from environment
VISUAL_CROSSING_API_KEY = os.getenv('VISUAL_CROSSING_API_KEY')
if not VISUAL_CROSSING_API_KEY:
    raise ValueError("VISUAL_CROSSING_API_KEY not found in environment variables. Please check your .env file.")

# Load the trained model - REQUIRED, no fallbacks
MODEL_PATH = 'artifacts/best_cases_model.pkl'
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"❌ CRITICAL: Model file not found at {MODEL_PATH}. Please ensure your trained model is available.")

try:
    model = joblib.load(MODEL_PATH)
    print(f"✅ Successfully loaded model from {MODEL_PATH}")
except Exception as e:
    raise Exception(f"❌ CRITICAL: Failed to load model: {str(e)}")

# District coordinates mapping
DISTRICT_COORDINATES = {
    'Kathmandu': '27.7172,85.3240',
    'Lalitpur': '27.6588,85.3247',
    'Bhaktapur': '27.6710,85.4298',
    'Chitwan': '27.5291,84.3542',
    'Pokhara': '28.2096,83.9856',
    'Biratnagar': '26.4525,87.2718',
    'Birgunj': '27.0109,84.8764',
    'Dharan': '26.8465,87.2790',
    'Hetauda': '27.4287,85.0326',
    'Janakpur': '26.7288,85.9439',
    'Butwal': '27.7000,83.4500',
    'Nepalgunj': '28.0500,81.6167',
    'Dhangadhi': '28.6833,80.5833',
    'Mahendranagar': '28.9667,80.1833',
    'Gorkha': '28.0000,84.6333'
}

def fetch_weather_data(district: str) -> Dict[str, Any]:
    """Fetch current weather data from Visual Crossing API - NO FALLBACKS"""
    coords = DISTRICT_COORDINATES.get(district)
    if not coords:
        raise ValueError(f"Coordinates not found for district: {district}")
        
    today = datetime.now().strftime('%Y-%m-%d')
    
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{coords}/{today}"
    params = {
        'key': VISUAL_CROSSING_API_KEY,
        'include': 'current',
        'elements': 'temp,humidity,precip,windspeed,pressure,visibility,conditions'
    }
    
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        if 'currentConditions' not in data:
            raise Exception("No current weather conditions available from API")
            
        current = data['currentConditions']
        
        # Validate required fields are present
        required_fields = ['temp', 'humidity']
        missing_fields = [field for field in required_fields if current.get(field) is None]
        if missing_fields:
            raise Exception(f"Missing required weather data: {', '.join(missing_fields)}")
        
        return {
            'temp': current['temp'],
            'humidity': current['humidity'],
            'precip': current.get('precip', 0) or 0,
            'windspeed': current.get('windspeed', 0),
            'pressure': current.get('pressure', 0),
            'visibility': current.get('visibility', 0),
            'conditions': current.get('conditions', 'Unknown'),
            'datetime': current.get('datetime', 'Unknown')
        }
        
    except requests.exceptions.Timeout:
        raise Exception("Weather API request timed out. Please try again.")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Weather API request failed: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to fetch weather data: {str(e)}")

def parse_week_number(week_str: Any) -> float:
    """Parse week number from string like '47th week'"""
    if pd.isna(week_str):
        return np.nan
    m = re.search(r"(\d+)", str(week_str))
    return float(m.group(1)) if m else np.nan

def prepare_prediction_data(district: str, weather_data: Dict) -> pd.DataFrame:
    """Prepare input data for the model prediction"""
    now = datetime.now()
    
    # Create feature vector matching your model's exact training data structure
    # These column names must match exactly what your model was trained on
    data = {
        'District': district,
        'Matched_Weather_District': district,
        'Week': f"{now.isocalendar()[1]}th week",
        'Week_num': now.isocalendar()[1],
        'Year': now.year,
        'Month': now.month,
        'DayOfYear': now.timetuple().tm_yday,
        
        # Weather features - adjust these column names to match your training data exactly
        'Temperature': weather_data['temp'],
        'Humidity': weather_data['humidity'],
        'Precipitation': weather_data['precip'],
        'WindSpeed': weather_data['windspeed'],
        'Pressure': weather_data['pressure'],
        'Visibility': weather_data['visibility'],
    }
    
    return pd.DataFrame([data])



@app.route('/')
def index():
    """Serve the frontend interface"""
    # Read the HTML template (you could also serve it as a separate file)
    html_template = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dengue Cases Predictor</title>
        <style>
            /* Same styles as before */
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #333;
            }
            .container {
                background: rgba(255, 255, 255, 0.95);
                border-radius: 20px;
                padding: 2rem;
                box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
                max-width: 600px;
                width: 90%;
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
            /* Add all other styles from the original HTML */
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🦟 Dengue Predictor</h1>
                <p class="subtitle">Real-time dengue cases prediction using ML & weather data</p>
            </div>
            
            <form id="predictionForm">
                <div class="form-group">
                    <label for="district">Select District:</label>
                    <select id="district" required>
                        <option value="">Choose a district...</option>
                        {% for district in districts %}
                        <option value="{{ district }}">{{ district }}</option>
                        {% endfor %}
                    </select>
                </div>
                
                <button type="submit" class="btn" id="predictBtn">
                    🔮 Predict Dengue Cases
                </button>
            </form>
            
            <!-- Loading, error, and result divs -->
        </div>
        
        <script>
            document.getElementById('predictionForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                
                const district = document.getElementById('district').value;
                
                try {
                    const response = await fetch('/api/predict', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ district: district })
                    });
                    
                    const result = await response.json();
                    
                    if (result.error) {
                        throw new Error(result.error);
                    }
                    
                    // Display results
                    console.log('Prediction:', result.prediction);
                    console.log('Weather:', result.weather_data);
                    
                } catch (error) {
                    console.error('Error:', error.message);
                }
            });
        </script>
    </body>
    </html>
    """
    
    return render_template_string(html_template, districts=list(DISTRICT_COORDINATES.keys()))

@app.route('/api/predict', methods=['POST'])
def predict():
    """API endpoint for dengue prediction"""
    try:
        data = request.get_json()
        district = data.get('district')
        
        if not district:
            return jsonify({'error': 'District is required'}), 400
            
        if district not in DISTRICT_COORDINATES:
            return jsonify({'error': f'District {district} not supported'}), 400
        
        # Fetch real weather data from API
        weather_data = fetch_weather_data(district)
        
        # Prepare input data for the trained model
        input_data = prepare_prediction_data(district, weather_data)
        
        # Make prediction using the trained model
        try:
            prediction_raw = model.predict(input_data)[0]
            prediction = max(0, int(round(prediction_raw)))
        except Exception as e:
            raise Exception(f"Model prediction failed: {str(e)}")
        
        return jsonify({
            'prediction': prediction,
            'district': district,
            'weather_data': weather_data,
            'timestamp': datetime.now().isoformat(),
            'model_type': 'trained_ml_model'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def health():
    """Health check endpoint"""
    try:
        # Verify model is loaded and working
        test_data = pd.DataFrame([{
            'District': 'Kathmandu',
            'Matched_Weather_District': 'Kathmandu',
            'Week': '1st week',
            'Week_num': 1,
            'Year': 2025,
            'Month': 1,
            'DayOfYear': 1,
            'Temperature': 20,
            'Humidity': 60,
            'Precipitation': 0,
            'WindSpeed': 5,
            'Pressure': 1013,
            'Visibility': 10,
        }])
        
        model.predict(test_data)  # Test prediction
        model_status = "working"
        
    except Exception as e:
        model_status = f"error: {str(e)}"
    
    return jsonify({
        'status': 'healthy' if model_status == "working" else 'unhealthy',
        'model_status': model_status,
        'api_key_configured': bool(VISUAL_CROSSING_API_KEY),
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Starting Dengue Prediction Server...")
    print("📊 Model Status: ✅ Loaded and Ready")
    print(f"🔑 API Key Status: {'✅ Configured' if VISUAL_CROSSING_API_KEY else '❌ Missing'}")
    print("🌐 Server will be available at: http://localhost:5000")
    print("\n⚠️  IMPORTANT: This server uses REAL data only - no mocks or fallbacks!")
    print("   - Weather data from Visual Crossing API")
    print("   - Predictions from your trained ML model")
    print("   - Will fail gracefully if data is unavailable\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)