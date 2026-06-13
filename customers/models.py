from django.db import models
from core.models import TimeStampedModel


class Customer(TimeStampedModel):
    CI_CEDULA = 'cedula'
    CI_PASAPORTE = 'pasaporte'
    CI_RUC = 'ruc'
    CI_CHOICES = [(CI_CEDULA, 'Cédula'), (CI_PASAPORTE, 'Pasaporte'), (CI_RUC, 'RUC')]

    doc_type = models.CharField('Tipo Doc.', max_length=20, choices=CI_CHOICES, default=CI_CEDULA)
    doc_number = models.CharField('Número Doc.', max_length=20, unique=True)
    first_name = models.CharField('Nombre', max_length=100)
    last_name = models.CharField('Apellido', max_length=100)
    phone = models.CharField('Teléfono', max_length=20, blank=True)
    email = models.EmailField('Correo', blank=True)
    address = models.CharField('Dirección', max_length=300, blank=True)
    birth_date = models.DateField('Fecha Nacimiento', null=True, blank=True)
    notes = models.TextField('Observaciones', blank=True)
    branch = models.ForeignKey('branches.Branch', on_delete=models.SET_NULL, null=True, blank=True, related_name='customers')
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.get_full_name()} - {self.doc_number}'

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()
