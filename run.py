import sys
import subprocess
from pathlib import Path

def main():

    print("\nAvvio del servizio...\n")

    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "src.api.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload",
            "--log-level", "info"
        ])
    except KeyboardInterrupt:
        print("\nServizio arrestato")
        sys.exit(0)


if __name__ == "__main__":
    main()