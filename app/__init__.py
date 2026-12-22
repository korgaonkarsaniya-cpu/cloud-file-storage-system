
from flask import Flask


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "change-this-before-deployment"

    @app.route("/")
    def home():
        return """
        <h1>Cloud File Storage System</h1>
        <p>Welcome to our cloud storage application!</p>
        <p>Project Status: Running Successfully</p>
        """

    return app
