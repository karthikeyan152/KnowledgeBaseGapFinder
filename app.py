from flask import Flask, render_template, request, redirect, url_for
from db import ensure_fallback_data, TICKETS_CSV_PATH
from ai_engine import run_kb_gap_analysis, get_current_kb_files

app = Flask(__name__)

# Run the setup function from db.py
ensure_fallback_data()

@app.route('/')
def index():
    return render_template('index.html', results=None, kb_files=get_current_kb_files())

@app.route('/upload-tickets', methods=['POST'])
def upload_tickets():
    if 'tickets_file' not in request.files:
        return redirect(url_for('index'))
    
    file = request.files['tickets_file']
    if file.filename == '':
        return redirect(url_for('index'))
        
    if file and file.filename.endswith('.csv'):
        file.save(TICKETS_CSV_PATH)
        return render_template('index.html', msg="Success: Custom tickets CSV uploaded successfully!", kb_files=get_current_kb_files())
        
    return redirect(url_for('index'))

@app.route('/analyze', methods=['POST'])
def analyze():
    results, error_message = run_kb_gap_analysis(TICKETS_CSV_PATH)
    if error_message:
        return render_template('index.html', msg=f"Error: {error_message}", results=None, kb_files=get_current_kb_files())
        
    return render_template('index.html', results=results, kb_files=get_current_kb_files())

if __name__ == '__main__':
    app.run(debug=True, port=5000)