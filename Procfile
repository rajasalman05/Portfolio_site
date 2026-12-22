release: python manage.py migrate
web: python manage.py migrate --noinput && python manage.py collectstatic --noinput && gunicorn portfolio_site.wsgi --workers 2 --timeout 60 --log-file -
