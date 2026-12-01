#!/usr/bin/env bash
set -o errexit

python -m pip install -r requirements.txt
npm ci --include=dev
npm run build
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py seed_store
python manage.py createsuperuser --noinput || true