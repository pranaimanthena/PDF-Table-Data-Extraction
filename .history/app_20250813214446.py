from flask import Flask, render_template, request
from logic import extract_tables_from_pdf, save_to_arangodb
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_pdf():
    if 'pdf' not in request.files:
        return "No file part", 400

    file = request.files['pdf']
    if file.filename == '':
        return "No selected file", 400

    # Get credentials from form
    db_url = request.form.get('db_url')
    db_name = request.form.get('db_name')
    username = request.form.get('username')
    password = request.form.get('password') or ''

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        tables = extract_tables_from_pdf(filepath)
        result_messages = save_to_arangodb(tables, db_url, db_name, username, password)
    except Exception as e:
        return f"An error occurred: {str(e)}", 500

    return render_template('success.html', messages=result_messages)

if __name__ == "__main__":
    app.run(debug=True)
