from django.db import models
from django.contrib.auth.models import User

# TU MODELO QUE YA TENIAS, NO SE TOCA
class visitantes(models.Model):
    nombre = models.CharField(max_length=100)
    correo = models.EmailField()
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

# PUNTO 1 - CATEGORIAS - YA CON IMAGEN
class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    nombre_imagen = models.CharField(max_length=100, blank=True, default='img3.jpeg', help_text='Ej: img3.jpeg, img4.jpeg, img6.jpeg')

    def __str__(self):
        return self.nombre

# PUNTO 1 - IMAGENES E INFORMACION
class Imagen(models.Model):
    titulo = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    nombre_imagen = models.CharField(max_length=100, blank=True, default='img1.jpeg', help_text='Ej: img10.jpeg')
    imagen = models.ImageField(upload_to='imagenes/', blank=True, null=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, null=True, blank=True)
    # NUEVO - LINK DE GOOGLE MAPS - NO TOCA LO DEMAS
    link_maps = models.URLField(max_length=500, blank=True, null=True, help_text='Pega aquí el link de Google Maps del lugar')

    def __str__(self):
        return self.titulo

# NUEVO - PUNTO 3 - GALERIA DE CADA LUGAR - CORREGIDO
class Galeria(models.Model):
    nombre = models.CharField(max_length=100, blank=True, default='Foto galeria')
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, help_text='¿A qué categoría pertenece la imagen principal?')
    imagen_principal = models.ForeignKey(Imagen, on_delete=models.CASCADE, related_name='galeria', help_text='¿A qué imagen quieres agregar esta galería?')
    imagen = models.ImageField(upload_to='galeria/', blank=True, null=True, help_text='Sube la foto de la galería')
    nombre_imagen = models.CharField(max_length=100, blank=True, default='img1.jpeg', help_text='O escribe el nombre si la tienes en static: Ej: img20.jpeg')

    def __str__(self):
        return f"{self.imagen_principal.titulo} - {self.nombre}"

# NUEVO - PERFIL DEL USUARIO - ESTO ERA LO QUE FALTABA
class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    foto = models.ImageField(upload_to='perfiles/', blank=True, null=True)

    def __str__(self):
        return self.user.username

# NUEVO - FAVORITOS ❤️ - SOLO ESTO SE AGREGO
class Favorito(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favoritos')
    imagen = models.ForeignKey(Imagen, on_delete=models.CASCADE, related_name='favoritos')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Para que no se pueda guardar 2 veces el mismo lugar
        unique_together = ('user', 'imagen')

    def __str__(self):
        return f"{self.user.username} ❤️ {self.imagen.titulo}"