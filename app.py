import os
import io
import json
import logging
from flask import Flask, render_template, request, jsonify, redirect, url_for
from werkzeug.utils import secure_filename
from pymongo import MongoClient
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev_key')
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Configure Logging
logging.basicConfig(level=logging.INFO)

# Configure Gemini AI
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    logging.warning("GEMINI_API_KEY not found in environment variables.")
else:
    # DEBUG: Print first few characters to verify loading (DO NOT PRINT FULL KEY IN PROD)
    logging.info(f"GEMINI_API_KEY loaded: {GEMINI_API_KEY[:5]}...{GEMINI_API_KEY[-5:]}")
    genai.configure(api_key=GEMINI_API_KEY)

# Configure MongoDB (Optional)
MONGO_URI = os.getenv('MONGO_URI')
mongo_client = None
db = None
if MONGO_URI:
    try:
        mongo_client = MongoClient(MONGO_URI)
        db = mongo_client.get_database()
        logging.info("Connected to MongoDB.")
    except Exception as e:
        logging.error(f"Failed to connect to MongoDB: {e}")

# Allowed Extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload')
def upload():
    return render_template('upload.html')

@app.route('/processing')
def processing():
    # This page might be used for client-side redirection or showing status
    return render_template('processing.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Determine/Validate MIME type
            mime_type = 'application/pdf' if filename.lower().endswith('.pdf') else 'image/jpeg'
            if filename.lower().endswith('.png'):
                mime_type = 'image/png'
                
            # Prepare content for Gemini
            # For Gemini 1.5, we can upload the file or pass data parts for smaller files.
            # We'll use the data parts approach for simplicity if file size permits (Flask limit is 16MB).
            
            with open(filepath, "rb") as f:
                file_data = f.read()

            content_part = {
                "mime_type": mime_type,
                "data": file_data
            }
            
            # Construct Prompt
            prompt = """
            You are a financial analyst.
            Analyze the uploaded financial report (Image or PDF).
            Extract all visible financial data including revenue, expenses, net profit, assets, liabilities, and growth metrics.
            Generate a structured professional financial analysis report with the following sections:

            1. Company Overview
            2. Revenue Analysis
            3. Profitability Insights
            4. Expense Evaluation
            5. Financial Ratios (if possible)
            6. Key Observations
            7. Risk Indicators
            8. Executive Summary

            Output the result as a structured JSON object with keys corresponding to the section titles (e.g., "company_overview", "revenue_analysis", etc.).
            Ensure the content within each section is formatted as clear text or bullet points where appropriate (you can use markdown).
            If any data is unclear, mention assumptions clearly.
            """
            
            # Call Gemini Vision Model (1.5 Flash supports PDF)
            model = genai.GenerativeModel('gemini-flash-latest')
            response = model.generate_content([prompt, content_part])
            
            # Parse Response (Handle potential markdown code blocks)
            raw_text = response.text
            json_start = raw_text.find('{')
            json_end = raw_text.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_str = raw_text[json_start:json_end]
                analysis_data = json.loads(json_str)
            else:
                # Fallback to raw text if JSON parsing fails
                analysis_data = {"raw_analysis": raw_text}

            # Save to MongoDB (Optional)
            report_id = None
            if db is not None:
                report_doc = {
                    'image_name': filename,
                    'extracted_data': analysis_data,
                    'created_at': datetime.datetime.utcnow()
                }
                result = db.financial_reports.insert_one(report_doc)
                report_id = str(result.inserted_id)
            
            # If no DB, we might return data directly or store temporarily in session/file
            # For now, let's return the data directly to the frontend
            return jsonify({'success': True, 'data': analysis_data, 'report_id': report_id})

        except Exception as e:
            logging.error(f"Analysis error: {e}")
            return jsonify({'error': str(e)}), 500
            
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/result/<id>')
def result(id):
    if id == 'temp':
        return render_template('result.html', report=None, is_temp=True)

    # Retrieve from MongoDB if available using ID
    if db is not None:
        from bson.objectid import ObjectId
        try:
            report = db.financial_reports.find_one({'_id': ObjectId(id)})
            if report:
                return render_template('result.html', report=report, is_temp=False)
        except:
             return render_template('result.html', error="Invalid Report ID", is_temp=False)
    
    return render_template('result.html', error="Report not found or DB not configured", is_temp=False)

@app.route('/about')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    app.run(debug=True)
