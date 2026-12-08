
#!/usr/bin/env bash
set -o errexit

# INSTALAR DEPENDENCIAS
pip install -r requirements.txt

# ARCHIVOS ESTATICOS
python manage.py collectstatic --no-input

# MIGRACIONES
python manage.py migrate

# IMPORTAR CONTENIDO INICIAL SI NO EXISTEN CATEGORIAS
CATEGORIAS=$(python manage.py shell -c "from visitantes.models import Categoria; print(Categoria.objects.count())" | tail -n 1)

if [ "$CATEGORIAS" = "0" ]; then
    python manage.py loaddata contenido_villa360.json
fi

# CREAR O ACTUALIZAR ADMINISTRADOR
python manage.py shell <<'PY'
import os
from django.contrib.auth import get_user_model

User = get_user_model()

username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "")

if not username or not password:
    raise Exception("Faltan las variables del administrador.")

user, created = User.objects.get_or_create(
    username=username,
    defaults={"email": email}
)

user.email = email
user.is_staff = True
user.is_superuser = True
user.is_active = True
user.set_password(password)
user.save()

print("Administrador creado correctamente." if created else "Administrador actualizado correctamente.")
PY
