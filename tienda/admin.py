# tienda/admin.py

from django.contrib import admin                  # Importar módulo admin
from .models import PerfilUsuario, Categoria, Producto, Proveedor, Cliente

# ==================================================================
# Configuración del Admin: Perfil Usuario
# ==================================================================
@admin.register(PerfilUsuario)                    # Decorador para registrar
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ['user', 'rol', 'telefono', 'departamento', 'activo']
    # Campos que se muestran en la lista
    
    list_filter = ['rol', 'activo']               # Filtros laterales
    search_fields = ['user__username', 'telefono']  # Búsqueda
    list_editable = ['activo']                    # Editable desde la lista

# ==================================================================
# Configuración del Admin: Categoría
# ==================================================================
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['id', 'nombre', 'fecha_creacion']
    search_fields = ['nombre']
    ordering = ['nombre']                         # Orden por defecto

# ==================================================================
# Configuración del Admin: Producto
# ==================================================================
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'precio', 'stock', 'categoria', 'activo']
    list_filter = ['activo', 'categoria']
    search_fields = ['nombre', 'descripcion']
    list_editable = ['precio', 'stock', 'activo']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    # Campos de solo lectura

# ==================================================================
# Configuración del Admin: Proveedor
# ==================================================================
@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'empresa', 'telefono', 'email']
    search_fields = ['nombre', 'empresa', 'email']

# ==================================================================
# Configuración del Admin: Cliente
# ==================================================================
@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nombre_completo', 'email', 'telefono', 'fecha_registro']
    search_fields = ['nombre', 'apellido', 'email']
    
    def nombre_completo(self, obj):               # Método personalizado
        return f"{obj.nombre} {obj.apellido}"
    nombre_completo.short_description = 'Nombre Completo'