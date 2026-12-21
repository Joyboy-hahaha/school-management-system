python manage.py collectstatic --noinput

python manage.py migrate

python manage.py seed_classes

python manage.py createsuperuser --noinput || true