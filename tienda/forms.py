# tienda/forms.py

from django import forms                          # Importar módulo de formularios
from .models import Producto, Categoria, Proveedor, Cliente, Venta, PerfilUsuario
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
# from django.contrib.auth.forms import SetPasswordForm

# ==================================================================
# FORMULARIO: Producto
# ==================================================================
class ProductoForm(forms.ModelForm):              # Hereda de ModelForm
    """Formulario para crear/editar productos"""
    
    class Meta:                                   # Configuración del formulario
        model = Producto                          # Modelo asociado
        fields = ['nombre', 'descripcion', 'precio', 'stock', 'categoria', 'activo']
        
        # Widgets: cómo se renderizan los campos
        widgets = {
            'nombre': forms.TextInput(attrs={     # Input de texto
                'class': 'form-control',          # Clase CSS de Bootstrap
                'placeholder': 'Nombre del producto'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,                        # Altura del textarea
                'placeholder': 'Descripción'
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',                   # Permite decimales
                'min': '0',                       # Valor mínimo
                'placeholder': '0.00'
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'categoria': forms.Select(attrs={     # Select (combobox)
                'class': 'form-control'
            }),
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'       # Checkbox de Bootstrap
            }),
        }
        
        # Labels personalizados
        labels = {
            'nombre': 'Nombre del Producto',
            'descripcion': 'Descripción',
            'precio': 'Precio ($)',
            'stock': 'Cantidad en Stock',
            'categoria': 'Categoría',
            'activo': 'Producto Activo',
        }

# ==================================================================
# FORMULARIO: Categoría
# ==================================================================
class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de la categoría'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }
        labels = {
            'nombre': 'Nombre',
            'descripcion': 'Descripción',
        }

# ==================================================================
# FORMULARIO: Proveedor
# ==================================================================
class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ['nombre', 'empresa', 'telefono', 'email', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'empresa': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={     # EmailInput valida formato
                'class': 'form-control',
                'placeholder': 'ejemplo@correo.com'
            }),
            'direccion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }

# ==================================================================
# FORMULARIO: Cliente
# ==================================================================
class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre', 'apellido', 'email', 'telefono', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }
        
# ==================================================================
# FORMULARIO: Venta
# ==================================================================
        
class VentaForm(forms.ModelForm):
    """Formulario para registrar una venta"""

    class Meta:
        model = Venta
        fields = ['cliente', 'producto', 'cantidad', 'vendedor']
        
        widgets = {
            'cliente': forms.Select(attrs={
                'class': 'form-control'
            }),
            'producto': forms.Select(attrs={
                'class': 'form-control'
            }),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1'
            }),
            'vendedor': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

        labels = {
            'cliente': 'Cliente',
            'producto': 'Producto',
            'cantidad': 'Cantidad',
            'vendedor': 'Vendedor',
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar vendedores: solo mostrar perfiles con rol 'vendedor', 'gerente' o 'administrador'
        self.fields['vendedor'].queryset = PerfilUsuario.objects.filter(
            rol__in=['vendedor', 'gerente', 'administrador']
        )

    def clean_cantidad(self):
        cantidad = self.cleaned_data.get('cantidad')
        if cantidad < 1:
            raise forms.ValidationError("La cantidad debe ser al menos 1")
        return cantidad

    def save(self, commit=True):
        venta = super().save(commit=False)
        # Calculamos el total automáticamente
        if venta.producto:
            venta.total = venta.producto.precio * venta.cantidad
        else:
            venta.total = 0

        if commit:
            venta.save()
        return venta
    
class PerfilUsuarioForm(forms.ModelForm):
    # Campos del User
    username = forms.CharField(
        max_length=150,
        required=True,
        label="Nombre de usuario",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        required=True,
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    
    # Campos de contraseña
    password1 = forms.CharField(
        label="Contraseña nueva",
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text="Dejar en blanco si no desea cambiar la contraseña"
    )
    password2 = forms.CharField(
        label="Confirmar contraseña",
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = PerfilUsuario
        fields = ['telefono', 'departamento', 'activo']  # rol se excluye
        widgets = {
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'departamento': forms.TextInput(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        # Recibir el usuario actual para validaciones
        self.user_instance = kwargs.pop('user_instance', None)
        super().__init__(*args, **kwargs)
        # Inicializar valores del User
        if self.user_instance:
            self.fields['username'].initial = self.user_instance.username
            self.fields['email'].initial = self.user_instance.email

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exclude(pk=self.user_instance.pk).exists():
            raise ValidationError("Este nombre de usuario ya está en uso.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exclude(pk=self.user_instance.pk).exists():
            raise ValidationError("Este correo electrónico ya está en uso.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 or password2:
            if password1 != password2:
                raise ValidationError("Las contraseñas no coinciden.")
            if len(password1) < 8:
                raise ValidationError("La contraseña debe tener al menos 8 caracteres.")

        return cleaned_data

    def save(self, commit=True):
        perfil = super().save(commit=False)
        # Guardar los cambios del usuario
        user = self.user_instance
        user.username = self.cleaned_data['username']
        user.email = self.cleaned_data['email']
        if self.cleaned_data['password1']:
            user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            perfil.save()
        return perfil