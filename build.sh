

#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input

python manage.py migrate

CATEGORIAS=$(python manage.py shell -c "from visitantes.models import Categoria; print(Categoria.objects.count())" | tail -n 1)

if [ "$CATEGORIAS" = "0" ]; then
    python manage.py loaddata contenido_villa360.json
fi


# CREAR ADMINISTRADOR EN RENDER
python manage.py shell <<'PY'
import os
from django.contrib.auth import get_user_model

User = get_user_model()

username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "")

if username and password:
    if User.objects.filter(username=username).exists():
        print("El administrador ya existe.")
    else:
        User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        print("Administrador creado correctamente.")
else:
    print("No se configuraron las credenciales de administrador.")
PY
