"""WSGI production entry point for Gunicorn / Waitress."""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run()
