import re
from flask import Flask, request, render_template
import requests
from datetime import datetime
import socket
import joblib
import os
import sys

# Initialize Flask Application
app = Flask(__name__)

# Telegram Bot Credentials
TOKEN = "7279484881:AAHQN-E1AAhZZyVVfPhG4U40-rWrvc6Aewk"
POLICE_GROUP_CHAT_ID = "1187069468" #ankit

# Load the trained machine learning model
try:
    vectorizer = joblib.load("vectorizer.pkl")
    model = joblib.load("narcotics_model.pkl")
except Exception as e:
    print("Error: ML model files not found. Please run train_model.py first.")
    sys.exit(1)

# Function to get the local server's IP address
def get_server_ip():
    hostname = socket.gethostname()
    return socket.gethostbyname(hostname)

# Function to get geographical location from an IP address using ipinfo.io
def get_location_from_ip(ip):
    try:
        response = requests.get(f"https://ipinfo.io/{ip}/json")
        data = response.json()
        location = data['loc'].split(',') 
        return {
            'latitude': location[0],
            'longitude': location[1]
        }
    except Exception as e:
        print(f"Error getting location: {e}")
        return {
            'latitude': 'Unknown',
            'longitude': 'Unknown'
        }

# Function to send an alert message to the Police Telegram Group
def send_alert(user_info, message):
    alert_message = (
        f"🚨 Alert: Narcotics-related activity detected!\n\n"
        f"User Info:\n"
        f" - IP: {user_info['ip']}\n"
        f" - Location: {user_info['location']}\n"
        f" - User-Agent: {user_info['user_agent']}\n"
        f" - OS: {user_info['os']}\n"
        f" - Server IP: {get_server_ip()}\n"
        f" - Time (IST): {user_info['time']}\n"
        f"Message: '{message}'\n"
    )
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={
        'chat_id': POLICE_GROUP_CHAT_ID,
        'text': alert_message
    })

# Route for the home page (displays index.html)
@app.route('/')
def home():
    return render_template('index.html')

# Route that receives form data and checks for narcotics
@app.route('/check', methods=['POST'])
def check():
    user_message = request.form['message'].lower()  
    
    # Collect information about the user submitting the message
    user_info = {
        'ip': request.remote_addr,
        'location': "User's Location",  
        'user_agent': request.user_agent.string,
        'os': request.user_agent.platform,
        'time': datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S')
    }

    # Perform detection using ML model
    vec_message = vectorizer.transform([user_message])
    prediction = model.predict(vec_message)[0]
    detected = bool(prediction)

    # If narcotics detected, send Telegram alert
    if detected:
        send_alert(user_info, user_message)
        return "Checking your requirements."
    else:
        return "Your requirements can't be fulfilled."

# Start the Flask development server
if __name__ == '__main__':
    app.run(debug=True)
