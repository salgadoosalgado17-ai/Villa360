

#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input

python manage.py migrate

CATEGORIAS=$(python manage.py shell -c "from visitantes.models import Categoria; print(Categoria.objects.count())" | tail -n 1)

if [ "$CATEGORIAS" = "0" ]; then
    python manage.py loaddata contenido_villa360.json
fi
