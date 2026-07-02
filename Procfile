web: gunicorn wsgi:app --workers 3 --threads 2 --timeout 30 --log-file -
release: flask db upgrade
