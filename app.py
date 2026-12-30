from flask import Flask
from db import init_db
from auth import auth_bp
from habits import habits_bp

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"

init_db()

app.register_blueprint(auth_bp)
app.register_blueprint(habits_bp)

if __name__ == "__main__":
    app.run(debug=True)