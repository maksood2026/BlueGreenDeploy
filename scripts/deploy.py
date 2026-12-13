import subprocess
import urllib.request
import json
import re
import shutil
import time
from pathlib import Path

NGINX_DIR = Path(r"C:\nginx\nginx-1.30.9")
NGINX_CONF = NGINX_DIR / "conf" / "nginx.conf"
NGINX_EXE = NGINX_DIR / "nginx.exe"

GREEN_URL = "http://127.0.0.1:5002/health"
PROXY_URL = "http://127.0.0.1:8081/health"


def health_check():

    print("\nChecking Green Environment...")

    try:
        with urllib.request.urlopen(GREEN_URL, timeout=5) as response:
            data = json.loads(response.read().decode())

            if data.get("environment") == "GREEN" and data.get("version") == "V2.0":
                print("Green Environment is HEALTHY!")
                return True

    except Exception as error:
        print("Health check failed:", error)

    return False


def get_approval():

    print("\nDeployment Approval Required")

    choice = input("Do you want to deploy GREEN V2.0? (yes/no): ")

    return choice.lower().strip() == "yes"


def update_config():

    original = NGINX_CONF.read_text(encoding="utf-8")

    updated, count = re.subn(
        r"(upstream\s+backend\s*\{[^}]*server\s+)127\.0\.0\.1:\d+(;)",
        r"\g<1>127.0.0.1:5002\2",
        original,
        count=1
    )

    if count != 1:
        raise RuntimeError("Nginx backend configuration not found!")

    backup = NGINX_CONF.with_suffix(".conf.bak")

    shutil.copy2(NGINX_CONF, backup)

    NGINX_CONF.write_text(updated, encoding="utf-8")

    return backup


def reload_nginx():

    subprocess.run(
        [str(NGINX_EXE), "-t"],
        cwd=str(NGINX_DIR),
        check=True
    )

    subprocess.run(
        [str(NGINX_EXE), "-s", "reload"],
        cwd=str(NGINX_DIR),
        check=True
    )


def verify_deployment():

    print("\nVerifying Green Deployment...")

    for attempt in range(1, 11):

        try:
            with urllib.request.urlopen(PROXY_URL, timeout=5) as response:
                data = json.loads(response.read().decode())

                if (
                    response.status == 200
                    and data.get("environment") == "GREEN"
                    and data.get("version") == "V2.0"
                ):
                    print("Green Deployment Verified!")
                    return True

        except Exception as error:
            print("Verification error:", error)

        print(f"Retrying... {attempt}/10")
        time.sleep(1)

    return False


def deploy():

    print("\n================================")
    print(" BLUE-GREEN DEPLOYMENT SYSTEM")
    print("================================")

    backup = None

    try:

        if not health_check():
            print("Deployment Aborted!")
            return

        if not get_approval():
            print("Deployment Cancelled!")
            return

        print("\nStarting Deployment...")

        backup = update_config()

        reload_nginx()

        if verify_deployment():

            print("\n================================")
            print(" DEPLOYMENT SUCCESSFUL!")
            print(" GREEN V2.0 IS LIVE")
            print("================================")

        else:
            raise RuntimeError("Deployment verification failed!")

    except Exception as error:

        print("\nDeployment Failed:", error)

        if backup and backup.exists():

            shutil.copy2(backup, NGINX_CONF)

            subprocess.run(
                [str(NGINX_EXE), "-s", "reload"],
                cwd=str(NGINX_DIR),
                check=True
            )

            print("Previous configuration restored!")


if __name__ == "__main__":
    deploy()