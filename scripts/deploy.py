import subprocess
import urllib.request
import json
import re
import shutil
import time
import os
import logging

from pathlib import Path
from logging.handlers import RotatingFileHandler

# =====================================
# PROJECT PATHS
# =====================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_DIR / "artifacts"
LOG_FILE = LOG_DIR / "deployment.log"

LOG_DIR.mkdir(exist_ok=True)

# =====================================
# LOGGING CONFIGURATION
# =====================================

logger = logging.getLogger("BlueGreenDeploy")
logger.setLevel(logging.INFO)

logger.handlers.clear()

file_handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=1024 * 1024,
    backupCount=5,
    encoding="utf-8"
)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# =====================================
# NGINX CONFIGURATION
# =====================================

NGINX_DIR = Path(r"C:\nginx\nginx-1.30.9")
NGINX_CONF = NGINX_DIR / "conf" / "nginx.conf"
NGINX_EXE = NGINX_DIR / "nginx.exe"

BLUE_URL = "http://127.0.0.1:5001/health"
GREEN_URL = "http://127.0.0.1:5002/health"
PROXY_URL = "http://127.0.0.1:8081/health"


# =====================================
# HEALTH CHECK
# =====================================

def check_health(url, environment, version):

    try:
        with urllib.request.urlopen(url, timeout=5) as response:

            data = json.loads(response.read().decode())

            healthy = (
                response.status == 200
                and data.get("environment") == environment
                and data.get("version") == version
            )

            if healthy:
                logger.info("%s health check PASSED", environment)
            else:
                logger.warning("%s health check FAILED", environment)

            return healthy

    except Exception as error:

        logger.error("Health check error: %s", error)
        print("Health check failed:", error)

        return False


def health_check():

    print("\nChecking Green Environment...")

    logger.info("Checking Green environment before deployment")

    if check_health(GREEN_URL, "GREEN", "V2.0"):

        print("Green Environment is HEALTHY!")
        return True

    logger.error("Green environment is unhealthy!")

    return False


# =====================================
# DEPLOYMENT APPROVAL
# =====================================

def get_approval():

    if os.getenv("GITHUB_ACTIONS") == "true":

        print("\nGitHub production approval granted!")

        logger.info("GitHub production approval granted")

        return True

    print("\nDeployment Approval Required")

    choice = input("Deploy GREEN V2.0? (yes/no): ")

    if choice.lower().strip() == "yes":

        logger.info("Manual deployment approval granted")

        return True

    logger.warning("Deployment cancelled by user")

    return False


# =====================================
# UPDATE NGINX CONFIGURATION
# =====================================

def update_config(port):

    logger.info("Updating Nginx upstream to port %s", port)

    original = NGINX_CONF.read_text(encoding="utf-8")

    updated, count = re.subn(
        r"(upstream\s+backend\s*\{[^}]*server\s+)127\.0\.0\.1:\d+(;)",
        rf"\g<1>127.0.0.1:{port}\2",
        original,
        count=1
    )

    if count != 1:

        logger.error("Nginx backend configuration not found")

        raise RuntimeError("Nginx backend configuration not found!")

    NGINX_CONF.write_text(updated, encoding="utf-8")

    logger.info("Nginx upstream updated successfully")


# =====================================
# NGINX RELOAD
# =====================================

def reload_nginx():

    logger.info("Testing Nginx configuration")

    subprocess.run(
        [
            str(NGINX_EXE),
            "-p", "C:/nginx/nginx-1.30.9/",
            "-c", "conf/nginx.conf",
            "-t"
        ],
        check=True
    )

    logger.info("Nginx configuration test passed")

    logger.info("Reloading Nginx")

    subprocess.run(
        [
            str(NGINX_EXE),
            "-p", "C:/nginx/nginx-1.30.9/",
            "-c", "conf/nginx.conf",
            "-s", "reload"
        ],
        check=True
    )

    logger.info("Nginx reloaded successfully")


# =====================================
# DEPLOYMENT VERIFICATION
# =====================================

def verify_deployment(environment, version):

    print(f"\nVerifying {environment} Deployment...")

    logger.info("Verifying %s deployment", environment)

    for attempt in range(1, 11):

        if check_health(PROXY_URL, environment, version):

            print(f"{environment} Deployment Verified!")

            logger.info("%s deployment verification PASSED", environment)

            return True

        logger.warning("Verification retry %s/10", attempt)

        print(f"Retrying... {attempt}/10")

        time.sleep(1)

    logger.error("%s deployment verification FAILED", environment)

    return False


# =====================================
# AUTOMATIC ROLLBACK
# =====================================

def rollback(backup):

    print("\nStarting Automatic Rollback...")

    logger.warning("Automatic rollback started")

    try:

        shutil.copy2(backup, NGINX_CONF)

        logger.info("Previous Nginx configuration restored")

        reload_nginx()

        if verify_deployment("BLUE", "V1.0"):

            print("Rollback Successful! BLUE V1.0 is LIVE.")

            logger.info("Rollback successful: BLUE V1.0 is LIVE")

            return True

        print("WARNING: Blue traffic verification failed!")

        logger.error("Rollback verification failed")

    except Exception:

        print("Rollback failed!")

        logger.exception("Rollback failed")

    return False


# =====================================
# MAIN DEPLOYMENT
# =====================================

def deploy():

    print("\n================================")
    print(" BLUE-GREEN DEPLOYMENT SYSTEM")
    print("================================")

    logger.info("========== NEW DEPLOYMENT STARTED ==========")

    backup = NGINX_CONF.with_suffix(".conf.bak")

    if not NGINX_CONF.exists():

        print("Nginx configuration file not found!")

        logger.error("Nginx configuration file not found")

        return

    shutil.copy2(NGINX_CONF, backup)

    logger.info("Nginx configuration backup created")

    try:

        if not health_check():

            raise RuntimeError("Green environment is unhealthy!")

        if not get_approval():

            print("Deployment Cancelled!")

            logger.warning("Deployment cancelled")

            return

        print("\nStarting Green Deployment...")

        logger.info("Starting Green V2.0 deployment")

        update_config(5002)

        reload_nginx()

        if not verify_deployment("GREEN", "V2.0"):

            raise RuntimeError("Green deployment verification failed!")

        print("\n================================")
        print(" DEPLOYMENT SUCCESSFUL!")
        print(" GREEN V2.0 IS LIVE")
        print("================================")

        logger.info("DEPLOYMENT SUCCESSFUL: GREEN V2.0 IS LIVE")

    except Exception as error:

        print("\nDeployment Failed:", error)

        logger.exception("Deployment failed: %s", error)

        rollback(backup)

    finally:

        logger.info("========== DEPLOYMENT PROCESS FINISHED ==========")


if __name__ == "__main__":

    deploy()
