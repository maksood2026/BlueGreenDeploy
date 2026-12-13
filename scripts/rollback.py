import subprocess
import requests
import re
from pathlib import Path

NGINX_DIR = Path(r"C:\nginx\nginx-1.30.9")
NGINX_EXE = NGINX_DIR / "nginx.exe"
NGINX_CONF = NGINX_DIR / "conf" / "nginx.conf"

BLUE_URL = "http://127.0.0.1:5001/health"
PROXY_URL = "http://127.0.0.1:8081/health"


def rollback():

    print("\nStarting Rollback...")

    try:
        if not NGINX_EXE.exists():
            raise FileNotFoundError(f"Nginx not found: {NGINX_EXE}")

        response = requests.get(BLUE_URL, timeout=5)
        response.raise_for_status()

        data = response.json()

        if data.get("environment") != "BLUE":
            print("Blue environment is unhealthy!")
            return

        print("Blue environment is healthy!")

        config = NGINX_CONF.read_text(encoding="utf-8")

        updated, count = re.subn(
            r"(upstream\s+backend\s*\{[^}]*server\s+)127\.0\.0\.1:\d+(;)",
            r"\g<1>127.0.0.1:5001\2",
            config,
            count=1
        )

        if count != 1:
            raise RuntimeError("Nginx backend configuration not found!")

        NGINX_CONF.write_text(updated, encoding="utf-8")

        subprocess.run(
            [
                str(NGINX_EXE),
                "-p", "C:/nginx/nginx-1.30.9/",
                "-c", "conf/nginx.conf",
                "-t"
            ],
            check=True
        )

        subprocess.run(
            [
                str(NGINX_EXE),
                "-p", "C:/nginx/nginx-1.30.9/",
                "-c", "conf/nginx.conf",
                "-s", "reload"
            ],
            check=True
        )

        for attempt in range(10):
            try:
                result = requests.get(PROXY_URL, timeout=5)
                result.raise_for_status()

                if (
                    result.json().get("environment") == "BLUE"
                    and result.json().get("version") == "V1.0"
                ):
                    print("\n================================")
                    print("ROLLBACK SUCCESSFUL!")
                    print("TRAFFIC SWITCHED TO BLUE V1.0")
                    print("================================")
                    return

            except requests.RequestException:
                pass

            import time
            time.sleep(1)

        raise RuntimeError("Blue traffic verification failed!")

    except Exception as error:
        print("Rollback failed:", error)


if __name__ == "__main__":
    rollback()