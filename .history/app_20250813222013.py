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
def upload():
    try:
        file = request.files['pdf']
        db_url = request.form['db_url']
        db_name = request.form['db_name']
        username = request.form['username']
        password = request.form['password']

        # ✅ Save uploaded file to a temporary location
        os.makedirs("uploads", exist_ok=True)
        pdf_path = os.path.join("uploads", file.filename)
        file.save(pdf_path)

        # ✅ Pass the file path to logic functions
        tables = extract_tables_from_pdf(pdf_path)
        save_to_arangodb(pdf_path, tables, db_url, db_name, username, password)

        return "Tables extracted and saved successfully!"
    except Exception as e:
        return f"An error occurred: {str(e)}"

if __name__ == "__main__":
    app.run(debug=True)
