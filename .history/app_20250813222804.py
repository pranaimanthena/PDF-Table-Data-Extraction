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

        # ✅ Save uploaded file
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        pdf_filename = secure_filename(file.filename)
        pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], pdf_filename)
        file.save(pdf_path)

        # ✅ Extract PDF name without extension
        pdf_name = os.path.splitext(pdf_filename)[0]

        # ✅ Extract tables
        tables = extract_tables_from_pdf(pdf_path)

        # ✅ Store messages for success page
        messages = []
        for idx, table in enumerate(tables, start=1):
            try:
                collection_name = f"{pdf_name}_table_{idx}"
                save_to_arangodb(db_url, db_name, username, password, collection_name, table)
                messages.append(f"Table {idx} saved to collection '{collection_name}'")
            except Exception as save_err:
                messages.append(f"Error saving table {idx}: {str(save_err)}")

        return render_template("success.html", messages=messages)

    except Exception as e:
        return f"An error occurred: {str(e)}"

if __name__ == "__main__":
    app.run(debug=True)
