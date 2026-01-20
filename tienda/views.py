# tienda/views.py

# Importaciones
from django.shortcuts import render, redirect, get_object_or_404  # Funciones básicas de Django
from django.contrib.auth import login, authenticate, logout        # Autenticación
from django.contrib.auth.decorators import login_required          # Decorador: requiere login
from django.contrib import messages                                # Mensajes flash
from .models import Categoria, Producto, Proveedor, Cliente, PerfilUsuario, Venta
from .forms import ProductoForm, CategoriaForm, ProveedorForm, ClienteForm, VentaForm, PerfilUsuarioForm
from django.contrib.auth.forms import AuthenticationForm 
from django.utils import timezone
from datetime import datetime, time
from django.utils import timezone
from django.db.models import Sum
import locale
from django.contrib.auth import update_session_auth_hash

# ==================================================================
# DECORADOR PERSONALIZADO: Verificar roles
# ==================================================================
def rol_requerido(*roles_permitidos):
    """
    Decorador que verifica si el usuario tiene uno de los roles permitidos.
    Uso: @rol_requerido('gerente', 'administrador')
    """
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            # 1. Verificar si está autenticado
            if not request.user.is_authenticated:
                messages.error(request, 'Debes iniciar sesión')
                return redirect('login')
            
            # 2. Si es superusuario, permitir siempre
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            
            # 3. Verificar rol del usuario
            try:
                perfil = request.user.perfil
                if perfil.rol in roles_permitidos:
                    return view_func(request, *args, **kwargs)
                else:
                    messages.error(request, f'Acceso denegado. Se requiere rol: {", ".join(roles_permitidos)}')
                    return redirect('home')
            except PerfilUsuario.DoesNotExist:
                messages.error(request, 'Tu cuenta no tiene perfil asignado')
                return redirect('home')
        
        return _wrapped_view
    return decorator

# ==================================================================
# VISTA: Login
# ==================================================================
def login_view(request):
    """Vista para el inicio de sesión"""
    if request.user.is_authenticated:            # Si ya está logueado
        return redirect('home')                   # Redirigir al home
    
    form = AuthenticationForm()
    
    if request.method == 'POST':                  # Si envió el formulario
        username = request.POST.get('username')   # Obtener datos del POST
        password = request.POST.get('password')
        form = AuthenticationForm(request, data=request.POST)
        
        user = authenticate(                      # Autenticar usuario
            request,
            username=username,
            password=password
        )
        
        if user is not None:                      # Si la autenticación fue exitosa
            login(request, user)                  # Iniciar sesión
            messages.success(request, f'Bienvenido {user.username}!')
            return redirect('home')
        else:                                     # Credenciales incorrectas
            messages.error(request, 'Usuario o contraseña incorrectos')
    
    return render(request, 'tienda/login.html', { 'form': form })  # Renderizar template

# ==================================================================
# VISTA: Logout
# ==================================================================
@login_required                                   # Requiere estar logueado
def logout_view(request):
    """Vista para cerrar sesión"""
    logout(request)                               # Cerrar sesión
    messages.success(request, 'Sesión cerrada exitosamente')
    return redirect('login')

# ==================================================================
# VISTA: Home (Dashboard)
# ==================================================================
@login_required
def home(request):
    """Vista del dashboard principal"""
    # Contar registros de cada modelo
    total_productos = Producto.objects.filter(activo=True).count()
    total_categorias = Categoria.objects.count()
    total_proveedores = Proveedor.objects.count()
    total_clientes = Cliente.objects.count()
    
    # Obtener productos recientes
    productos_recientes = Producto.objects.filter(activo=True)[:5]
    
    hoy = timezone.localtime(timezone.now())
    inicio_dia = datetime.combine(hoy, time.min)   # 00:00:00
    fin_dia = datetime.combine(hoy, time.max)
    ventas_hoy = Venta.objects.filter(fecha_venta__gte=inicio_dia, fecha_venta__lte=fin_dia)
    total_ventas = sum([venta.total_calculado for venta in ventas_hoy])
    
    # Pasar datos al template
    context = {
        'total_productos': total_productos,
        'total_categorias': total_categorias,
        'total_proveedores': total_proveedores,
        'total_clientes': total_clientes,
        'productos_recientes': productos_recientes,
        'total_ventas': total_ventas
    }
    
    return render(request, 'tienda/home.html', context)

# ==================================================================
# VISTAS: CRUD de Productos
# ==================================================================

@login_required
def producto_lista(request):
    """Lista todos los productos"""
    productos = Producto.objects.filter(activo=True)  # Solo productos activos
    
    # Verificar permisos del usuario
    puede_crear = request.user.is_superuser or request.user.perfil.tiene_permiso_escritura()
    puede_editar = request.user.is_superuser or request.user.perfil.tiene_permiso_escritura()
    puede_eliminar = request.user.is_superuser or request.user.perfil.tiene_permiso_eliminacion()
    
    context = {
        'productos': productos,
        'puede_crear': puede_crear,
        'puede_editar': puede_editar,
        'puede_eliminar': puede_eliminar,
    }
    return render(request, 'tienda/producto_lista.html', context)

@login_required
@rol_requerido('gerente', 'administrador')        # Solo gerente y admin
def producto_crear(request):
    """Crear un nuevo producto"""
    if request.method == 'POST':                   # Si envió el formulario
        form = ProductoForm(request.POST)          # Crear formulario con datos POST
        if form.is_valid():                        # Validar formulario
            producto = form.save()                 # Guardar en BD
            messages.success(request, f'Producto {producto.nombre} creado exitosamente')
            return redirect('producto_lista')
    else:
        form = ProductoForm()                      # Formulario vacío
    
    context = {'form': form, 'accion': 'Crear', 'titulo': 'Crear producto'}
    return render(request, 'tienda/producto_form.html', context)

@login_required
@rol_requerido('gerente', 'administrador')
def producto_editar(request, pk):
    """Editar un producto existente"""
    producto = get_object_or_404(Producto, pk=pk)  # Obtener o 404
    
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)  # Formulario con datos del producto
        if form.is_valid():
            form.save()
            messages.success(request, f'Producto {producto.nombre} actualizado')
            return redirect('producto_lista')
    else:
        form = ProductoForm(instance=producto)
    
    context = {'form': form, 'accion': 'Editar', 'producto': producto, 'titulo': 'Editar producto'}
    return render(request, 'tienda/producto_form.html', context)

@login_required
@rol_requerido('administrador')                    # Solo administrador
def producto_eliminar(request, pk):
    """Eliminar (desactivar) un producto"""
    producto = get_object_or_404(Producto, pk=pk)
    
    if request.method == 'POST':
        producto.activo = False                    # Eliminación lógica
        producto.save()
        messages.success(request, f'Producto {producto.nombre} eliminado')
        return redirect('producto_lista')
    
    return render(request, 'tienda/producto_eliminar.html', {'producto': producto})
  
# ============ VISTAS CRUD PARA CATEGORÍAS ============
@login_required
# @rol_requerido('gerente', 'administrador', 'vendedor') 
def categoria_lista(request):
    """Vista que lista todas las categorías"""
    categorias = Categoria.objects.all()
    return render(request, 'tienda/categoria_lista.html', {'categorias': categorias})


@login_required
@rol_requerido('gerente', 'administrador')  # Solo Gerente y Administrador
def categoria_crear(request):
    """Vista para crear una nueva categoría"""
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada exitosamente')
            return redirect('categoria_lista')
    else:
        form = CategoriaForm()
    
    return render(request, 'tienda/categoria_form.html', {'form': form, 'accion': 'Crear', 'title': 'Crear Categoría'})


@login_required
@rol_requerido('gerente', 'administrador')
def categoria_editar(request, pk):
    """Vista para editar una categoría existente"""
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada exitosamente')
            return redirect('categoria_lista')
    else:
        form = CategoriaForm(instance=categoria)
    
    return render(request, 'tienda/categoria_form.html', {'form': form, 'accion': 'Editar', 'title': 'Editar Categoría'})


@login_required
@rol_requerido('administrador')  # Solo Administrador
def categoria_eliminar(request, pk):
    """Vista para eliminar una categoría"""
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada exitosamente')
        return redirect('categoria_lista')
    
    return render(request, 'tienda/categoria_eliminar.html', {'categoria': categoria})


# ============ VISTAS CRUD PARA PROVEEDORES ============
@login_required
@rol_requerido('gerente', 'administrador', 'vendedor')  # Vendedor NO puede ver proveedores
def proveedor_lista(request):
    """Vista que lista todos los proveedores"""
    proveedores = Proveedor.objects.all()
    return render(request, 'tienda/proveedor_lista.html', {'proveedores': proveedores})


@login_required
@rol_requerido('gerente', 'administrador')  # Solo Gerente y Administrador
def proveedor_crear(request):
    """Vista para crear un nuevo proveedor"""
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor creado exitosamente')
            return redirect('proveedor_lista')
    else:
        form = ProveedorForm()
    
    return render(request, 'tienda/proveedor_form.html', {'form': form, 'accion': 'Crear', 'titulo': 'Registrar proveedor'})


@login_required
@rol_requerido('gerente', 'administrador')
def proveedor_editar(request, pk):
    """Vista para editar un proveedor existente"""
    proveedor = get_object_or_404(Proveedor, pk=pk)
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor actualizado exitosamente')
            return redirect('proveedor_lista')
    else:
        form = ProveedorForm(instance=proveedor)
    
    return render(request, 'tienda/proveedor_form.html', {'form': form, 'accion': 'Editar', 'titulo': 'Editar proveedor'})


@login_required
@rol_requerido('administrador')
def proveedor_eliminar(request, pk):
    """Vista para eliminar un proveedor"""
    proveedor = get_object_or_404(Proveedor, pk=pk)
    if request.method == 'POST':
        proveedor.delete()
        messages.success(request, 'Proveedor eliminado exitosamente')
        return redirect('proveedor_lista')
    
    return render(request, 'tienda/proveedor_eliminar.html', {'proveedor': proveedor})


# ============ VISTAS CRUD PARA CLIENTES ============
@login_required
@rol_requerido('gerente', 'administrador', 'vendedor')
def cliente_lista(request):
    """Vista que lista todos los clientes"""
    clientes = Cliente.objects.all()
    return render(request, 'tienda/cliente_lista.html', {'clientes': clientes})


@login_required
@rol_requerido('gerente', 'administrador')
def cliente_crear(request):
    """Vista para crear un nuevo cliente"""
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente creado exitosamente')
            return redirect('cliente_lista')
    else:
        form = ClienteForm()
    
    return render(request, 'tienda/cliente_form.html', {'form': form, 'accion': 'Crear', 'titulo': 'Registrar cliente'})


@login_required
@rol_requerido('gerente', 'administrador')
def cliente_editar(request, pk):
    """Vista para editar un cliente existente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado exitosamente')
            return redirect('cliente_lista')
    else:
        form = ClienteForm(instance=cliente)
    
    return render(request, 'tienda/cliente_form.html', {'form': form, 'accion': 'Editar', 'titulo': 'Editar cliente'})


@login_required
@rol_requerido('administrador')
def cliente_eliminar(request, pk):
    """Vista para eliminar un cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente eliminado exitosamente')
        return redirect('cliente_lista')
    
    return render(request, 'tienda/cliente_eliminar.html', {'cliente': cliente})

@login_required
@rol_requerido('gerente', 'administrador')
def reporte_ventas_hoy(request):
    # obtener la fecha "hoy" en la zona local de Django
    tz = timezone.get_current_timezone()
    hoy = timezone.localtime(timezone.now()).date()

    # construir inicio y fin del día en la zona local
    inicio_dia = datetime.combine(hoy, time.min)   # 00:00:00
    fin_dia = datetime.combine(hoy, time.max)      # 23:59:59.999999

    # hacer aware si es necesario (para Django con USE_TZ = True)
    if timezone.is_naive(inicio_dia):
        inicio_dia = timezone.make_aware(inicio_dia, tz)
    if timezone.is_naive(fin_dia):
        fin_dia = timezone.make_aware(fin_dia, tz)

    # filtrar por rango (asegura incluir todas las ventas del día)
    ventas_hoy = Venta.objects.filter(fecha_venta__gte=inicio_dia, fecha_venta__lte=fin_dia)

    # sumar
    total_ventas = ventas_hoy.aggregate(total=Sum('total'))['total'] or 0

    context = {
        'ventas_hoy': ventas_hoy,
        'total_ventas': total_ventas,
        'fecha': hoy,
    }
    return render(request, 'tienda/reporte_ventas.html', context)

@login_required
@rol_requerido('gerente', 'administrador', 'vendedor')
def ventas_lista(request):
    """Vista temporal para mostrar la plantilla del reporte de ventas"""
    hoy = timezone.localtime(timezone.now())
    try:
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  # Linux/macOS
    except locale.Error:
        locale.setlocale(locale.LC_TIME, 'es_MX.UTF-8')  # Windows / México

    fecha_formateada = hoy.strftime('%A, %d %B %Y').capitalize()
    inicio_dia = datetime.combine(hoy, time.min)   # 00:00:00
    fin_dia = datetime.combine(hoy, time.max)      # 23:59:59.999999
    
    # Filtrar las ventas del día actual
    ventas_hoy = Venta.objects.filter(fecha_venta__gte=inicio_dia, fecha_venta__lte=fin_dia)

    # Calcular totales y promedios
    total_ventas = sum([venta.total_calculado for venta in ventas_hoy])
    num_ventas = ventas_hoy.count()
    promedio_venta = total_ventas / num_ventas if num_ventas > 0 else 0
    
    context = {
        'fecha_formateada': fecha_formateada,
        'ventas_hoy': ventas_hoy,
        'total_ventas': total_ventas,
        'num_ventas': num_ventas,
        'promedio_venta': promedio_venta,
    }
    return render(request, 'tienda/ventas_lista.html', context)

@login_required
@rol_requerido('administrador', 'gerente')
def registrar_venta(request):
    """
    Vista para registrar una nueva venta.
    El vendedor se asigna automáticamente según el usuario logueado.
    """
    # Intentamos obtener el perfil del usuario logueado

    if request.method == 'POST':
        form = VentaForm(request.POST)
        if form.is_valid():
            venta = form.save(commit=False)
            venta.save()
            messages.success(request, f"Venta registrada con éxito. Total: ${venta.total}")
            return redirect('ventas_lista')  # Ajusta según tu URL de lista de ventas
        else:
            messages.error(request, "Por favor corrige los errores en el formulario")
    else:
        form = VentaForm()

    context = {
        'form': form
    }
    return render(request, 'tienda/registrar_venta.html', context)

@login_required
def perfil_usuario(request):
    """
    Vista para que un usuario consulte su propio perfil.
    Solo usuarios autenticados pueden acceder.
    """
    # Obtenemos el perfil del usuario actualmente logueado
    try:
        perfil = request.user.perfil
    except PerfilUsuario.DoesNotExist:
        perfil = None  # En caso de que no exista un perfil asociado

    context = {
        'perfil': perfil
    }

    return render(request, 'tienda/perfil_usuario.html', context)

@login_required
def editar_perfil(request):
    perfil = request.user.perfil

    if request.method == 'POST':
        form = PerfilUsuarioForm(request.POST, instance=perfil, user_instance=request.user)
        if form.is_valid():
            form.save()
            # Mantener sesión activa si se cambió la contraseña
            if form.cleaned_data['password1']:
                update_session_auth_hash(request, request.user)
            messages.success(request, "Tu perfil ha sido actualizado correctamente.")
            return redirect('perfil_usuario')
        else:
            messages.error(request, "Por favor corrige los errores en el formulario.")
    else:
        form = PerfilUsuarioForm(instance=perfil, user_instance=request.user)

    return render(request, 'tienda/editar_perfil.html', {'form': form})

@login_required  # Solo usuarios autenticados
def historial_compras(request):
    """
    Muestra el historial de compras del cliente actual.
    Se filtra por email del usuario autenticado.
    """
    # Obtener el cliente asociado al usuario actual
    cliente = get_object_or_404(PerfilUsuario, id=request.user.perfil.id)

    # Filtrar las ventas de ese cliente
    ventas = Venta.objects.filter(cliente_id=request.user.perfil.id).order_by('-fecha_venta')

    context = {
        'ventas': ventas,
        'cliente': cliente,
        'titulo': 'Historial de compras'
    }
    return render(request, 'tienda/historial_compras.html', context)