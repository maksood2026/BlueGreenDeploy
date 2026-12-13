import subprocess
import urllib.request
import json
import re
import shutil
import time
import os
from pathlib import Path

NGINX_DIR = Path(r"C:\nginx\nginx-1.30.9")
NGINX_CONF = NGINX_DIR / "conf" / "nginx.conf"
NGINX_EXE = NGINX_DIR / "nginx.exe"

BLUE_URL = "http://127.0.0.1:5001/health"
GREEN_URL = "http://127.0.0.1:5002/health"
PROXY_URL = "http://127.0.0.1:8081/health"


def check_health(url, environment, version):
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read().decode())

            return (
                response.status == 200
                and data.get("environment") == environment
                and data.get("version") == version
            )

    except Exception as error:
        print("Health check failed:", error)
        return False


def health_check():
    print("\nChecking Green Environment...")

    if check_health(GREEN_URL, "GREEN", "V2.0"):
        print("Green Environment is HEALTHY!")
        return True

    return False


def get_approval():

    # GitHub Environment approval is already completed.
    if os.getenv("GITHUB_ACTIONS") == "true":
        print("\nGitHub production approval granted!")
        return True

    # Manual approval for local deployment.
    print("\nDeployment Approval Required")
    choice = input("Deploy GREEN V2.0? (yes/no): ")

    return choice.lower().strip() == "yes"


def update_config(port):

    original = NGINX_CONF.read_text(encoding="utf-8")

    updated, count = re.subn(
        r"(upstream\s+backend\s*\{[^}]*server\s+)127\.0\.0\.1:\d+(;)",
        rf"\g<1>127.0.0.1:{port}\2",
        original,
        count=1
    )

    if count != 1:
        raise RuntimeError("Nginx backend configuration not found!")

    NGINX_CONF.write_text(updated, encoding="utf-8")


def reload_nginx():

    # Test Nginx configuration
    subprocess.run(
        [
            str(NGINX_EXE),
            "-p", "C:/nginx/nginx-1.30.9/",
            "-c", "conf/nginx.conf",
            "-t"
        ],
        check=True
    )

    # Reload Nginx
    subprocess.run(
        [
            str(NGINX_EXE),
            "-p", "C:/nginx/nginx-1.30.9/",
            "-c", "conf/nginx.conf",
            "-s", "reload"
        ],
        check=True
    )


def verify_deployment(environment, version):

    print(f"\nVerifying {environment} Deployment...")

    for attempt in range(1, 11):

        if check_health(PROXY_URL, environment, version):
            print(f"{environment} Deployment Verified!")
            return True

        print(f"Retrying... {attempt}/10")
        time.sleep(1)

    return False


def rollback(backup):

    print("\nStarting Automatic Rollback...")

    try:
        shutil.copy2(backup, NGINX_CONF)

        reload_nginx()

        if verify_deployment("BLUE", "V1.0"):
            print("Rollback Successful! BLUE V1.0 is LIVE.")
            return True

        print("WARNING: Blue traffic verification failed!")

    except Exception as error:
        print("Rollback failed:", error)

    return False


def deploy():

    print("\n================================")
    print(" BLUE-GREEN DEPLOYMENT SYSTEM")
    print("================================")

    backup = NGINX_CONF.with_suffix(".conf.bak")

    if not NGINX_CONF.exists():
        print("Nginx configuration file not found!")
        return

    shutil.copy2(NGINX_CONF, backup)

    try:

        if not health_check():
            raise RuntimeError("Green environment is unhealthy!")

        if not get_approval():
            print("Deployment Cancelled!")
            return

        print("\nStarting Green Deployment...")

        update_config(5002)

        reload_nginx()

        if not verify_deployment("GREEN", "V2.0"):
            raise RuntimeError("Green deployment verification failed!")

        print("\n================================")
        print(" DEPLOYMENT SUCCESSFUL!")
        print(" GREEN V2.0 IS LIVE")
        print("================================")

    except Exception as error:

        print("\nDeployment Failed:", error)

        rollback(backup)


if __name__ == "__main__":
    deploy()