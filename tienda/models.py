# tienda/models.py

from django.db import models                      # Importa models para crear tablas en la BD
from django.contrib.auth.models import User       # Importa modelo User (usuario de Django)

# ==================================================================
# MODELO 1: PERFIL DE USUARIO
# ==================================================================
class PerfilUsuario(models.Model):
    # Opciones para el campo 'rol'
    ROLES = (                                     # Tupla de tuplas con opciones
        ('vendedor', 'Vendedor'),                # (valor_bd, valor_mostrado)
        ('gerente', 'Gerente'),
        ('administrador', 'Administrador'),
    )
    
    # Campos del modelo
    user = models.OneToOneField(                 # Relación 1:1 con User
        User,                                     # Modelo relacionado
        on_delete=models.CASCADE,                 # Si eliminas User, eliminas Perfil
        related_name='perfil'                     # Acceso: user.perfil
    )
    rol = models.CharField(                       # Campo texto para rol
        max_length=20,                            # Máximo 20 caracteres
        choices=ROLES,                            # Solo valores de ROLES
        default='vendedor'                        # Valor por defecto
    )
    telefono = models.CharField(                  # Teléfono
        max_length=15,
        blank=True,                               # Puede estar vacío
        null=True                                 # Puede ser NULL
    )
    departamento = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )
    fecha_contratacion = models.DateField(        # Fecha
        auto_now_add=True                         # Se pone automáticamente
    )
    activo = models.BooleanField(default=True)    # True/False
    
    def __str__(self):                            # Cómo se muestra el objeto
        return f"{self.user.username}"
    
    class Meta:                                   # Configuración del modelo
        verbose_name = "Perfil de Usuario"        # Nombre singular
        verbose_name_plural = "Perfiles de Usuario"
    
    # Métodos personalizados
    def es_vendedor(self):
        return self.rol == 'vendedor'
    
    def es_gerente(self):
        return self.rol == 'gerente'
    
    def es_administrador(self):
        return self.rol == 'administrador'
    
    def tiene_permiso_escritura(self):
        return self.rol in ['gerente', 'administrador']
    
    def tiene_permiso_eliminacion(self):
        # Solo Administrador puede eliminar
        return self.rol == 'administrador'

# ==================================================================
# MODELO 2: CATEGORÍA
# ==================================================================
class Categoria(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)     # Nombre de categoría
    descripcion = models.TextField(               # Descripción opcional
        blank=True,
        null=True
    )
    fecha_creacion = models.DateTimeField(        # Fecha y hora
        auto_now_add=True
    )
    
    def __str__(self):
        return self.nombre
    
    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ['nombre']                     # Ordena alfabéticamente

# ==================================================================
# MODELO 3: PROVEEDOR
# ==================================================================
class Proveedor(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=200)     # Nombre del contacto
    empresa = models.CharField(max_length=200)    # Nombre de la empresa
    telefono = models.CharField(max_length=15)
    email = models.EmailField()                   # Valida formato email
    direccion = models.TextField()
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.nombre} - {self.empresa}"
    
    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"
        ordering = ['empresa']
        
# ==================================================================
# MODELO 4: PRODUCTO
# ==================================================================
class Producto(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    precio = models.DecimalField(                 # Precio con decimales
        max_digits=10,                            # Máx: 99999999.99
        decimal_places=2                          # 2 decimales
    )
    stock = models.IntegerField(default=0)        # Cantidad en inventario
    categoria = models.ForeignKey(                # Llave foránea a Categoría
        Categoria,
        on_delete=models.CASCADE,                 # Si borras categoría, borras productos
        related_name='productos'                  # categoria.productos.all()
    )
    proveedores = models.ManyToManyField(
        Proveedor,
        related_name='productos',
        blank=True
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(   # Se actualiza automáticamente
        auto_now=True
    )
    activo = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.nombre} - ${self.precio}"
    
    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['-fecha_creacion']            # Más recientes primero

# ==================================================================
# MODELO 5: CLIENTE
# ==================================================================
class Cliente(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    email = models.EmailField(
        max_length=191,                           # Máx 191 para MySQL utf8mb4
        unique=True                               # Email debe ser único
    )
    telefono = models.CharField(max_length=15)
    direccion = models.TextField()
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.nombre} {self.apellido}"
    
    @property                                     # Propiedad (se accede sin paréntesis)
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"  # En template: {{ cliente.nombre_completo }}
    
    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['apellido', 'nombre']
        
# Modelo 5: Venta (Transacción)
class Venta(models.Model):
    # fecha_venta = models.DateTimeField(auto_now_add=True) # Fecha y hora de la venta.
    # total = models.DecimalField(max_digits=10, decimal_places=2) # Total de la venta.
    # cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True, blank=True) # Cliente asociado (opcional, SET_NULL al eliminar cliente).
    # vendido_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True) # Usuario que realizó la venta (opcional, SET_NULL al eliminar usuario).

    id = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name='ventas',
        null=True
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='ventas',
        null=True
    )
    cantidad = models.IntegerField(default=1)
    fecha_venta = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    vendedor = models.ForeignKey(
        PerfilUsuario,
        on_delete=models.SET_NULL,
        null=True,
        related_name='ventas_realizadas'
    )

    class Meta:
        verbose_name = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering = ['-fecha_venta']

    def __str__(self):
        return f"Venta #{self.id} - Total: {self.total}" # Representación en string con ID y total.
    
    @property
    def nombre_producto(self):
        """Retorna el nombre del producto"""
        if self.producto:
            return self.producto.nombre
        return "Sin producto"

    @property
    def nombre_vendedor(self):
        """Retorna el nombre de usuario del vendedor"""
        if self.vendedor:
            return self.vendedor.user.username
        return "Sin vendedor"
    
    @property
    def nombre_cliente(self):
        """Retorna el nombre completo del cliente"""
        if self.cliente:
            return self.cliente.nombre_completo
        return "Sin cliente"
    
    @property
    def precio_unitario(self):
        """Retorna el precio unitario del producto"""
        if self.producto:
            return self.producto.precio
        return 0

    @property
    def total_calculado(self):
        """Retorna el total multiplicando precio unitario por cantidad"""
        return self.precio_unitario * self.cantidad