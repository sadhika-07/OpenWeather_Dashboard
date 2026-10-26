import os
from pathlib import Path
 
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request,render_template
 
 
# Load environment variables from the .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
 
# Create the Flask application
app = Flask(__name__)
 
# Read the OpenWeather API key
API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()
 
# OpenWeather API endpoints
GEOCODING_URL = "https://api.openweathermap.org/geo/1.0/direct"
WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
 
# Values that indicate an API key has not been configured
PLACEHOLDER_KEYS = {
    "",
    "your_openweather_api_key_here",
    "your_new_rotated_api_key",
    "your_new_rotated_api_key_value",
}

@app.route("/")
def home():
    return render_template("index.html")

# --------------------------------------------------
# 1. Health Check API
# --------------------------------------------------
@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "success",
        "message": "WeatherHub backend is running"
    }), 200
 
 
# --------------------------------------------------
# 2. Get Current Weather API
# --------------------------------------------------
@app.route("/api/weather/current", methods=["GET"])
def current_weather():
 
    # Read query parameters
    city = request.args.get("city", "").strip()
    country = request.args.get("country", "").strip().upper()
 
    # Validate city
    if not city:
        return jsonify({
            "status": "error",
            "message": "Please provide a city name."
        }), 400
 
    # Validate API key configuration
    if API_KEY.lower() in PLACEHOLDER_KEYS:
        return jsonify({
            "status": "error",
            "message": "OpenWeather API key is not configured. "
                       "Please check your .env file."
        }), 500
 
    # Prepare location query
    location_query = f"{city},{country}" if country else city
 
    try:
        # Step 1: Find the city coordinates
        geo_response = requests.get(
            GEOCODING_URL,
            params={
                "q": location_query,
                "limit": 1,
                "appid": API_KEY
            },
            timeout=10
        )
 
        # Handle Geocoding API errors
        if geo_response.status_code == 401:
            return jsonify({
                "status": "error",
                "message": "OpenWeather rejected the API key. "
                           "Check its validity and activation status."
            }), 502
 
        if geo_response.status_code == 429:
            return jsonify({
                "status": "error",
                "message": "OpenWeather API rate limit reached."
            }), 503
 
        if geo_response.status_code != 200:
            return jsonify({
                "status": "error",
                "message": "Unable to search for the requested city."
            }), 502
 
        locations = geo_response.json()
 
        # Check whether the city was found
        if not locations:
            return jsonify({
                "status": "error",
                "message": "City not found. Please check the city name."
            }), 404
 
        latitude = locations[0]["lat"]
        longitude = locations[0]["lon"]
 
        # Step 2: Fetch current weather using coordinates
        weather_response = requests.get(
            WEATHER_URL,
            params={
                "lat": latitude,
                "lon": longitude,
                "appid": API_KEY,
                "units": "metric"
            },
            timeout=10
        )
 
        # Handle Current Weather API errors
        if weather_response.status_code == 401:
            return jsonify({
                "status": "error",
                "message": "OpenWeather rejected the API key. "
                           "Check its validity and activation status."
            }), 502
 
        if weather_response.status_code == 429:
            return jsonify({
                "status": "error",
                "message": "OpenWeather API rate limit reached."
            }), 503
 
        if weather_response.status_code != 200:
            return jsonify({
                "status": "error",
                "message": "Unable to retrieve current weather."
            }), 502
 
        weather = weather_response.json()
 
        # Step 3: Extract the required weather information
        main = weather["main"]
        condition = weather["weather"][0]
        wind = weather.get("wind", {})
        system = weather.get("sys", {})
 
        # Step 4: Return a clean JSON response
        return jsonify({
            "status": "success",
            "data": {
                "city": weather["name"],
                "country": system.get("country"),
                "latitude": latitude,
                "longitude": longitude,
                "temperature_c": main["temp"],
                "feels_like_c": main["feels_like"],
                "minimum_temperature_c": main.get("temp_min"),
                "maximum_temperature_c": main.get("temp_max"),
                "humidity_percent": main["humidity"],
                "pressure_hpa": main["pressure"],
                "wind_speed_mps": wind.get("speed"),
                "visibility_m": weather.get("visibility"),
                "description": condition["description"],
                "icon": condition["icon"],
                "sunrise": system.get("sunrise"),
                "sunset": system.get("sunset"),
                "observed_at": weather.get("dt")
            }
        }), 200
 
    except requests.exceptions.Timeout:
        return jsonify({
            "status": "error",
            "message": "The weather service took too long to respond."
        }), 504
 
    except requests.exceptions.RequestException:
        return jsonify({
            "status": "error",
            "message": "Unable to connect to the weather service."
        }), 502
 
    except (ValueError, KeyError, IndexError, TypeError):
        return jsonify({
            "status": "error",
            "message": "Received an invalid response from the weather service."
        }), 502
 
# --------------------------------------------------
# 3. Get Five-Day Weather Forecast API
# --------------------------------------------------
@app.route("/api/weather/forecast", methods=["GET"])
def weather_forecast():
 
    # Read city and country from query parameters
    city = request.args.get("city", "").strip()
    country = request.args.get("country", "").strip().upper()
 
    # Validate city
    if not city:
        return jsonify({
            "status": "error",
            "message": "Please provide a city name."
        }), 400
 
    # Validate API key
    if API_KEY.lower() in PLACEHOLDER_KEYS:
        return jsonify({
            "status": "error",
            "message": "OpenWeather API key is not configured."
        }), 500
 
    location_query = f"{city},{country}" if country else city
 
    try:
        # Step 1: Find the city's coordinates
        geo_response = requests.get(
            GEOCODING_URL,
            params={
                "q": location_query,
                "limit": 1,
                "appid": API_KEY
            },
            timeout=10
        )
 
        if geo_response.status_code == 401:
            return jsonify({
                "status": "error",
                "message": "OpenWeather rejected the API key."
            }), 502
 
        if geo_response.status_code == 429:
            return jsonify({
                "status": "error",
                "message": "Weather API rate limit reached."
            }), 503
 
        if geo_response.status_code != 200:
            return jsonify({
                "status": "error",
                "message": "Unable to search for this city."
            }), 502
 
        locations = geo_response.json()
 
        if not locations:
            return jsonify({
                "status": "error",
                "message": "City not found."
            }), 404
 
        latitude = locations[0]["lat"]
        longitude = locations[0]["lon"]
 
        # Step 2: Request the five-day forecast
        forecast_response = requests.get(
            FORECAST_URL,
            params={
                "lat": latitude,
                "lon": longitude,
                "appid": API_KEY,
                "units": "metric"
            },
            timeout=10
        )
 
        if forecast_response.status_code == 401:
            return jsonify({
                "status": "error",
                "message": "OpenWeather rejected the API key."
            }), 502
 
        if forecast_response.status_code == 429:
            return jsonify({
                "status": "error",
                "message": "Weather API rate limit reached."
            }), 503
 
        if forecast_response.status_code != 200:
            return jsonify({
                "status": "error",
                "message": "Unable to retrieve the forecast."
            }), 502
 
        forecast_data = forecast_response.json()
 
        # Step 3: Extract the required forecast information
        forecast_list = []
 
        for item in forecast_data.get("list", []):
 
            main = item.get("main", {})
            weather_info = item.get("weather", [{}])[0]
 
            forecast_list.append({
                "forecast_time_utc": item.get("dt_txt"),
                "temperature_c": main.get("temp"),
                "feels_like_c": main.get("feels_like"),
                "humidity_percent": main.get("humidity"),
                "description": weather_info.get("description"),
                "icon": weather_info.get("icon"),
                "wind_speed_mps": item.get(
                    "wind", {}
                ).get("speed"),
                "precipitation_probability_percent": round(
                    item.get("pop", 0) * 100
                )
            })
 
        # Step 4: Return the forecast as JSON
        return jsonify({
            "status": "success",
            "data": {
                "city": forecast_data["city"]["name"],
                "country": forecast_data["city"]["country"],
                "timezone_offset_seconds": forecast_data["city"]["timezone"],
                "forecast_count": len(forecast_list),
                "forecast": forecast_list
            }
        }), 200
 
    except requests.exceptions.Timeout:
        return jsonify({
            "status": "error",
            "message": "The weather service took too long to respond."
        }), 504
 
    except requests.exceptions.RequestException:
        return jsonify({
            "status": "error",
            "message": "Unable to connect to the weather service."
        }), 502
 
    except (ValueError, KeyError, IndexError, TypeError):
        return jsonify({
            "status": "error",
            "message": "Received an invalid forecast response."
        }), 502
 
# --------------------------------------------------
# Run the application
# --------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)