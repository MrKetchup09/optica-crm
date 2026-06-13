from django.db import models
from core.models import TimeStampedModel


class Appointment(TimeStampedModel):
    PENDING = 'pending'
    CONFIRMED = 'confirmed'
    ATTENDED = 'attended'
    CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (PENDING, 'Pendiente'), (CONFIRMED, 'Confirmada'),
        (ATTENDED, 'Atendida'), (CANCELLED, 'Cancelada')
    ]

    customer = models.ForeignKey('customers.Customer', on_delete=models.CASCADE, related_name='appointments')
    branch = models.ForeignKey('branches.Branch', on_delete=models.CASCADE, related_name='appointments')
    optometrist = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='appointments')
    date = models.DateField('Fecha')
    time = models.TimeField('Hora')
    duration_minutes = models.IntegerField('Duración (min)', default=30)
    status = models.CharField('Estado', max_length=20, choices=STATUS_CHOICES, default=PENDING)
    reason = models.CharField('Motivo', max_length=300, blank=True)
    notes = models.TextField('Notas', blank=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='created_appointments')

    class Meta:
        verbose_name = 'Cita'
        verbose_name_plural = 'Citas'
        ordering = ['date', 'time']

    def __str__(self): return f'Cita {self.customer} - {self.date} {self.time}'
