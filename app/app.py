from flask import Flask, render_template
import os

app = Flask(__name__)

# Security Configuration
app.config["DEBUG"] = False
app.config["TESTING"] = False
app.config["SECRET_KEY"] = os.environ.get(
    "FLASK_SECRET_KEY",
    "local-development-key"
)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return {
        "status": "healthy",
        "version": "V1.0",
        "environment": "BLUE"
    }, 200


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )