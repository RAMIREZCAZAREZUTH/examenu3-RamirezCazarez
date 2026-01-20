from django.contrib.auth.models import User
from tienda.models import PerfilUsuario

# ============ USUARIO 4: CLIENTE ============
username_cliente = 'cliente'
password = 'cliente123'

print(f"👤 Creando usuario: {username_cliente}...")
user_cliente, created = User.objects.get_or_create(
    username=username_cliente,
    defaults={
        'email': 'cliente@tienda.com',
        'first_name': 'Luis',
        'last_name': 'Cliente'
    }
)

if created:
    user_cliente.set_password(password)
    user_cliente.is_staff = False      # No puede acceder a /admin/
    user_cliente.is_superuser = False  # No es superusuario
    user_cliente.save()
    print(f"   ✅ Usuario '{username_cliente}' creado")
else:
    user_cliente.set_password(password)
    user_cliente.save()
    print(f"   ⚠️  Usuario '{username_cliente}' ya existía, contraseña actualizada")

# Crear o actualizar perfil de cliente
perfil_cliente, created = PerfilUsuario.objects.get_or_create(
    user=user_cliente,
    defaults={
        'rol': 'cliente',
        'telefono': '555-0004',
        'departamento': 'Clientes',
        'activo': True
    }
)

if not created:
    perfil_cliente.rol = 'cliente'
    perfil_cliente.telefono = '555-0004'
    perfil_cliente.departamento = 'Clientes'
    perfil_cliente.activo = True
    perfil_cliente.save()

print(f"   🎭 Rol asignado: CLIENTE")
print(f"   📧 Email: cliente@tienda.com")
print(f"   🔑 Contraseña: {password}")
print()
