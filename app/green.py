from flask import Flask, render_template_string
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

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Green Environment</title>

        <style>
            body {
                font-family: Arial;
                background: #e5ffe9;
                text-align: center;
                padding: 80px;
            }

            .container {
                background: white;
                padding: 40px;
                border-radius: 15px;
                max-width: 500px;
                margin: auto;
            }

            h1 {
                color: #16833b;
            }

            .version {
                font-size: 24px;
                font-weight: bold;
            }

            .status {
                color: green;
                font-weight: bold;
            }
        </style>
    </head>

    <body>
        <div class="container">
            <h1>GREEN ENVIRONMENT</h1>

            <p class="version">
                Application Version: V2.0
            </p>

            <p>Welcome to BlueGreenDeploy Project!</p>

            <p>New Features Successfully Deployed!</p>

            <p class="status">STATUS: READY</p>
        </div>
    </body>
    </html>
    """)


@app.route("/health")
def health():

    return {
        "status": "healthy",
        "version": "V2.0",
        "environment": "GREEN"
    }, 200


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5002,
        debug=False
    )