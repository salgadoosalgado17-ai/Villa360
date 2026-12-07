from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('inicio/', views.inicio, name='inicio'),
    path('registro/', views.registro, name='registro'),
    path('bienvenida/', views.bienvenida, name='bienvenida'),
    path('ayuda/', views.ayuda_view, name='ayuda'),
    path('acerca/', views.acerca, name='acerca'),
    path('multimedia/', views.multimedia_view, name='multimedia'),
    path('artesanias/', views.artesanias_view, name='artesanias'),
    path('artesanias2/', views.artesanias2_view, name='artesanias2'),
    path('gastronomia/', views.gastronomia_view, name='gastronomia'),
    path('gastronomia2/', views.gastronomia2_view, name='gastronomia2'),
    path('lugares/', views.lugares_view, name='lugares'),
    path('lugares2/', views.lugares2_view, name='lugares2'),
    path('logout/', views.logout_view, name='logout'),

    # PANEL ADMIN
    path('panel-admin/', views.panel_admin, name='panel_admin'),
    path('eliminar-usuario/<int:id>/', views.eliminar_usuario, name='eliminar_usuario'),
    path('agregar-categoria/', views.agregar_categoria, name='agregar_categoria'),
    path('eliminar-categoria/<int:id>/', views.eliminar_categoria, name='eliminar_categoria'),
    path('agregar-imagen/', views.agregar_imagen, name='agregar_imagen'),
    path('eliminar-imagen/<int:id>/', views.eliminar_imagen, name='eliminar_imagen'),

    # EDITAR IMAGEN PARA PONERLE SU MAPS
    path('editar-imagen/<int:id>/', views.editar_imagen, name='editar_imagen'),

    # GALERIA
    path('agregar-galeria/', views.agregar_galeria, name='agregar_galeria'),
    path('eliminar-galeria/<int:id>/', views.eliminar_galeria, name='eliminar_galeria'),
    path('editar-galeria/<int:id>/', views.editar_galeria, name='editar_galeria'),

    # CATEGORIAS DINAMICAS
    path('categoria/<int:id>/', views.categoria_detalle, name='categoria_detalle'),

    # NUEVO - SUGERENCIAS MIENTRAS ESCRIBES
    path('categoria/<int:id>/sugerencias/', views.sugerencias_lugares, name='sugerencias_lugares'),

    # DETALLE DE CADA LUGAR
    path('lugar/<int:id>/', views.lugar_detalle, name='lugar_detalle'),
    path('lugar/<int:id>/galeria/', views.galeria_view, name='galeria'),
    path('editar-usuario/<int:id>/', views.editar_usuario, name='editar_usuario'),

    # PERFIL - VER Y EDITAR
    path('perfil/', views.perfil, name='perfil'),
    path('perfil/editar/', views.editar_perfil, name='editar_perfil'),

    # NUEVO - FAVORITOS ❤️
    path('lugar/<int:id>/favorito/', views.toggle_favorito, name='toggle_favorito'),
]