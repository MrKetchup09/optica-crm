from django.db import models
from core.models import TimeStampedModel


class Branch(TimeStampedModel):
    name = models.CharField('Nombre', max_length=200)
    code = models.CharField('Código', max_length=20, unique=True)
    address = models.CharField('Dirección', max_length=300)
    city = models.CharField('Ciudad', max_length=100)
    province = models.CharField('Provincia', max_length=100)
    country = models.CharField('País', max_length=100, default='Ecuador')
    phone = models.CharField('Teléfono', max_length=20, blank=True)
    email = models.EmailField('Correo', blank=True)
    manager = models.CharField('Responsable', max_length=200, blank=True)
    is_active = models.BooleanField('Activa', default=True)
    config = models.JSONField('Configuración', default=dict, blank=True)

    class Meta:
        verbose_name = 'Sucursal'
        verbose_name_plural = 'Sucursales'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'
