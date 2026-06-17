import os
import sys
from flask import Flask, request, send_file, render_template, redirect, url_for
import pandas as pd

# Ensure project root is in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.cleaner import DataCleaner
from src.excel_generator import create_excel_report
from src.report_generator import generate_html_dashboard

app = Flask(__name__, template_folder='templates')
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
app.config['OUTPUT_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'output')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB limit

# Ensure folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    """Renders the landing page."""
    # Since we are using a simple structure, let's load templates/index.html
    return render_template('index.html')

@app.route('/clean', methods=['POST'])
def clean_file():
    """Handles uploaded raw CSV, cleans it, and returns the dashboard HTML."""
    if 'file' not in request.files:
        return redirect(url_for('index'))
        
    file = request.files['file']
    if file.filename == '':
        return redirect(url_for('index'))
        
    if file and file.filename.endswith('.csv'):
        # Save upload file
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'uploaded_raw_data.csv')
        file.save(upload_path)
        
        # Run pipeline
        try:
            return run_pipeline_and_serve(upload_path)
        except Exception as e:
            return f"An error occurred during cleaning: {str(e)}", 500
            
    return "Invalid file format. Please upload a CSV file.", 400

@app.route('/clean-sample', methods=['POST'])
def clean_sample():
    """Runs the pipeline on the pre-generated sample CSV."""
    sample_path = os.path.join(app.config['UPLOAD_FOLDER'], 'raw_sales_data.csv')
    if not os.path.exists(sample_path):
        # Fallback to generate it if missing
        from scripts.generate_messy_data import generate_messy_data
        generate_messy_data(sample_path, 1000)
        
    try:
        return run_pipeline_and_serve(sample_path)
    except Exception as e:
        return f"An error occurred during sample cleaning: {str(e)}", 500

def run_pipeline_and_serve(input_path):
    """Runs data cleaning, excel report, and HTML dashboard, then returns the HTML."""
    cleaner = DataCleaner()
    raw_df = cleaner.load_data(input_path)
    
    # Detect raw issues
    issues = cleaner.detect_issues()
    
    # Run cleaning
    cleaned_df, log = cleaner.clean()
    
    # Validate
    cleaner.validate()
    
    # Output paths
    cleaned_csv_path = os.path.join(app.config['OUTPUT_FOLDER'], 'cleaned_sales_data.csv')
    excel_path = os.path.join(app.config['OUTPUT_FOLDER'], 'sales_report.xlsx')
    html_path = os.path.join(app.config['OUTPUT_FOLDER'], 'dashboard.html')
    
    # Export cleaned dataset
    cleaner.export(cleaned_csv_path)
    
    # Generate Excel Report
    create_excel_report(raw_df, cleaned_df, issues, cleaner.metrics, log, excel_path)
    
    # Generate HTML dashboard (passing excel_path to embed it!)
    generate_html_dashboard(cleaned_df, raw_df, issues, cleaner.metrics, log, html_path, excel_path=excel_path)
    
    # Return the generated HTML file directly
    return send_file(html_path)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
