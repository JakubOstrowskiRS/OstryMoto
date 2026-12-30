"""Uruchomienie: python run.py

Wymaga pliku .env skopiowanego z .env.example.
Strona: http://127.0.0.1:8080/
"""

import os

from dotenv import load_dotenv

load_dotenv()

from server.app import create_app

app = create_app()


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8080"))
    env = os.environ.get("FLASK_ENV", "development")

    if env == "production":
        secret = os.environ.get("SECRET_KEY", "")
        token = os.environ.get("ADMIN_TOKEN", "")
        if secret in ("", "dev-only-change-me", "zmien-ten-klucz") or token in ("", "zmien-ten-kod"):
            raise SystemExit("Przed startem produkcyjnym ustaw własny SECRET_KEY i ADMIN_TOKEN w pliku .env.")
        from waitress import serve

        serve(app, host=host, port=port)
        return

    app.run(host=host, port=port, debug=env == "development")


if __name__ == "__main__":
    main()
