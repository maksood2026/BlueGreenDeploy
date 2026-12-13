import subprocess
import requests

NGINX_CONF = r"C:\nginx\nginx-1.30.9\conf\nginx.conf"
NGINX_DIR = r"C:\nginx\nginx-1.30.9"

BLUE_URL = "http://127.0.0.1:5001/health"

def rollback():

    print("Starting Rollback...")

    try:
        response = requests.get(BLUE_URL, timeout=5)

        if response.status_code != 200:
            print("Blue environment is unhealthy!")
            return

        print("Blue environment is healthy!")

        with open(NGINX_CONF, "r") as file:
            config = file.read()

        config = config.replace(
            "server 127.0.0.1:5002;",
            "server 127.0.0.1:5001;"
        )

        with open(NGINX_CONF, "w") as file:
            file.write(config)

        subprocess.run(
            ["nginx.exe", "-s", "reload"],
            cwd=NGINX_DIR,
            check=True
        )

        print("Rollback successful!")
        print("Traffic switched to BLUE V1.0")

    except Exception as error:
        print("Rollback failed:", error)


if __name__ == "__main__":
    rollback()