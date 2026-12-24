
from flask import Flask, render_template
import os

# Import modules
from modules.database import init_db
from modules.authentication import auth as auth_bp
from modules.complaint import complaint_bp
from modules.staff import staff_bp
from modules.data_analysis import analysis_bp
from modules.student import student_bp


# Create Flask application
app = Flask(__name__)

app.secret_key = "smart_sanitation_secret_key"
init_db()

# Upload folder configuration
app.config['UPLOAD_FOLDER'] = os.path.join(
    'static', 'uploads', 'complaint_images'
)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(complaint_bp)
app.register_blueprint(staff_bp)
app.register_blueprint(analysis_bp)
app.register_blueprint(student_bp)


# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Error Page
@app.errorhandler(404)
def page_not_found(error):
    return render_template('error.html'), 404


# Run Application
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
