#!/bin/sh
set -e

python manage.py migrate --noinput
python manage.py collectstatic --noinput

# t3.small(2GB) 기준 워커 2개. 사양을 올리면 GUNICORN_WORKERS로 늘리세요.
exec gunicorn config.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers "${GUNICORN_WORKERS:-2}" \
  --timeout 60 \
  --access-logfile - \
  --error-logfile -
