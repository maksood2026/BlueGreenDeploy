import urllib.request
import json
import logging
from pathlib import Path
from datetime import datetime

# Project Paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_DIR / "artifacts"

LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "monitoring.log"

# Logging Configuration
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# Environment URLs
ENVIRONMENTS = {
    "BLUE": {
        "url": "http://127.0.0.1:5001/health",
        "version": "V1.0"
    },
    "GREEN": {
        "url": "http://127.0.0.1:5002/health",
        "version": "V2.0"
    },
    "NGINX": {
        "url": "http://127.0.0.1:8081/health"
    }
}


def check_service(name, url, expected_version=None):

    try:
        with urllib.request.urlopen(url, timeout=5) as response:

            data = json.loads(response.read().decode())

            status = response.status
            version = data.get("version")
            environment = data.get("environment")

            if expected_version and version != expected_version:
                raise ValueError("Unexpected application version")

            if status == 200:

                print(f"[HEALTHY] {name}")
                print(f"Status: {status}")
                print(f"Environment: {environment}")
                print(f"Version: {version}")

                logging.info(
                    "%s HEALTHY | Environment=%s | Version=%s",
                    name, environment, version
                )

                return True

    except Exception as error:

        print(f"[UNHEALTHY] {name}")
        print("Error:", error)

        logging.error("%s UNHEALTHY | %s", name, error)

        return False


def monitor():

    print("\n================================")
    print(" BLUE-GREEN HEALTH MONITORING")
    print("================================")

    print("\nMonitoring Time:", datetime.now())

    results = {}

    for name, config in ENVIRONMENTS.items():

        print(f"\nChecking {name}...")

        results[name] = check_service(
            name,
            config["url"],
            config.get("version")
        )

    print("\n================================")
    print(" MONITORING SUMMARY")
    print("================================")

    for name, status in results.items():

        print(f"{name}: {'HEALTHY' if status else 'UNHEALTHY'}")

    if all(results.values()):

        print("\nALL SERVICES ARE HEALTHY!")
        logging.info("All services are healthy")

    else:

        print("\nWARNING: SOME SERVICES ARE UNHEALTHY!")
        logging.warning("One or more services are unhealthy")


if __name__ == "__main__":
    monitor()