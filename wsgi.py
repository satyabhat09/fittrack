"""
WSGI entrypoint.

Gunicorn imports this module and calls `app`. Locally you can also run
`python wsgi.py` for Flask's dev server, but Gunicorn is what Render uses
in production (see Procfile).
"""
import os

from app import create_app

app = create_app(os.environ.get("FLASK_ENV", "production"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
