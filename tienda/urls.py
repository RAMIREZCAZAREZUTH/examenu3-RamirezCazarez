# tienda/urls.py

from django.urls import path                      # Importar función path
from . import views                               # Importar vistas de este módulo

# Lista de patrones de URL
urlpatterns = [
    # ==== Autenticación ====
    path('', views.login_view, name='login'),     # URL: / → vista login_view
    path('logout/', views.logout_view, name='logout'),
    
    # ==== Dashboard ====
    path('home/', views.home, name='home'),       # URL: /home/ → vista home
    
    # ==== Productos ====
    path('productos/', views.producto_lista, name='producto_lista'),
    path('productos/crear/', views.producto_crear, name='producto_crear'),
    path('productos/editar/<int:pk>/', views.producto_editar, name='producto_editar'),
    # <int:pk> = parámetro entero que se pasa a la vista
    path('productos/eliminar/<int:pk>/', views.producto_eliminar, name='producto_eliminar'),
    
    # ==== Categorías ====
    path('categorias/', views.categoria_lista, name='categoria_lista'),
    path('categorias/crear/', views.categoria_crear, name='categoria_crear'),
    path('categorias/editar/<int:pk>/', views.categoria_editar, name='categoria_editar'),
    path('categorias/eliminar/<int:pk>/', views.categoria_eliminar, name='categoria_eliminar'),
    
    # ==== Proveedores ====
    path('proveedores/', views.proveedor_lista, name='proveedor_lista'),
    path('proveedores/crear/', views.proveedor_crear, name='proveedor_crear'),
    path('proveedores/editar/<int:pk>/', views.proveedor_editar, name='proveedor_editar'),
    path('proveedores/eliminar/<int:pk>/', views.proveedor_eliminar, name='proveedor_eliminar'),
    
    # ==== Clientes ====
    path('clientes/', views.cliente_lista, name='cliente_lista'),
    path('clientes/crear/', views.cliente_crear, name='cliente_crear'),
    path('clientes/editar/<int:pk>/', views.cliente_editar, name='cliente_editar'),
    path('clientes/eliminar/<int:pk>/', views.cliente_eliminar, name='cliente_eliminar'),
    
    # ==== Ventas ====
    path('ventas/', views.ventas_lista, name='ventas_lista'),
    path('crear_ventas/', views.registrar_venta, name='ventas_crear'),
    
    # ==== Perfil ====
    path('perfil/', views.perfil_usuario, name='perfil_usuario'),
    path('perfil/editar', views.editar_perfil, name='editar_perfil'),
    path('historial/', views.historial_compras, name='historial_compras')
    
    # path('reporte_ventas/', views.reporte_ventas_hoy, name='reporte_ventas')
]