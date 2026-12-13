import sys
import os

sys.path.insert(0, os.path.abspath("app"))

from app import app as blue_app
from green import app as green_app


def test_blue_home():
    client = blue_app.test_client()
    response = client.get("/")
    assert response.status_code == 200


def test_blue_health():
    client = blue_app.test_client()
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["environment"] == "BLUE"


def test_green_health():
    client = green_app.test_client()
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["environment"] == "GREEN"