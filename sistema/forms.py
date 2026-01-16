from django import forms

class LoginForm(forms.Form):
    rut = forms.CharField(
        label='RUT',
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: 11.111.111-1'
        })
    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese su contraseña'
        })
    )

class VehiculoForm(forms.Form):
    TIPO_REGISTRO_CHOICES = [
        ('interno', 'Vehículo Interno'),
        ('externo', 'Visita / Externo'),
    ]
    
    TIPO_VEHICULO_CHOICES = [
        ('auto', 'Auto'),
        ('camion', 'Camión'),
        ('moto', 'Moto'),
        ('camioneta', 'Camioneta'),
        ('otro', 'Otro'),
    ]
    
    tipo_registro = forms.ChoiceField(
        label='Tipo de Registro',
        choices=TIPO_REGISTRO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    patente = forms.CharField(
        label='Patente',
        max_length=10,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: AB123CD'
        })
    )
    
    color = forms.CharField(
        label='Color',
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: Rojo, Azul, Negro'
        })
    )
    
    tipo_vehiculo = forms.ChoiceField(
        label='Tipo de Vehículo',
        choices=TIPO_VEHICULO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    descripcion = forms.CharField(
        label='Descripción Adicional',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Observaciones adicionales...'
        })
    )

class PersonaForm(forms.Form):
    nombre = forms.CharField(
        label='Nombre Completo',
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: Juan Pérez González'
        })
    )
    
    rut = forms.CharField(
        label='RUT',
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: 12.345.678-9'
        })
    )
    
    empresa = forms.CharField(
        label='Empresa / Institución',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre de la empresa'
        })
    )
    
    motivo = forms.CharField(
        label='Motivo de Visita',
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: Reunión, Entrega, Visita'
        })
    )
    
    persona_visita = forms.CharField(
        label='Persona a Visitar',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre de la persona a visitar'
        })
    )