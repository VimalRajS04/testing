from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Secret key for session management
app.secret_key = 'your_secret_key_here'

# Define the allowed passwords for each subject
subjects_passwords = {
    "Math": "math123",
    "Science": "science123",
    "English": "english123"
}

# Allowed file extensions
ALLOWED_EXTENSIONS = {'xlsx'}

# Function to check if the file is allowed
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Route for login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        subject = request.form['subject']
        password = request.form['password']

        # Check if the password matches the subject
        if subjects_passwords.get(subject) == password:
            # Set the session with the subject
            session['subject'] = subject
            return redirect(url_for('upload_file', subject=subject))
        else:
            return render_template('login.html', error="Invalid credentials, please try again.")
    return render_template('login.html')

# Route for file upload
@app.route('/upload/<subject>', methods=['GET', 'POST'])
def upload_file(subject):
    # Ensure the teacher is logged in
    if 'subject' not in session or session['subject'] != subject:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template('upload.html', subject=subject, error="No file selected.")
        
        file = request.files['file']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join('uploads', filename)
            file.save(file_path)
            
            # Read the Excel file into a pandas DataFrame
            df = pd.read_excel(file_path)
            
            # Display the DataFrame (just for demonstration)
            return render_template('display_excel.html', tables=[df.to_html(classes='data', header="true")], title=f"{subject} Results")

    return render_template('upload.html', subject=subject)

# Route to log out
@app.route('/logout')
def logout():
    session.pop('subject', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
