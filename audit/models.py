from django.db import models


class AuditLog(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField('Acción', max_length=50)
    path = models.CharField('Ruta', max_length=300, blank=True)
    model_name = models.CharField('Modelo', max_length=100, blank=True)
    object_id = models.CharField('ID Objeto', max_length=50, blank=True)
    object_repr = models.TextField('Objeto', blank=True)
    changes = models.JSONField('Cambios', default=dict, blank=True)
    ip_address = models.GenericIPAddressField('IP', null=True)
    branch = models.ForeignKey('branches.Branch', on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField('Fecha/Hora', auto_now_add=True)

    class Meta:
        verbose_name = 'Registro de Auditoría'
        verbose_name_plural = 'Registros de Auditoría'
        ordering = ['-timestamp']

    def __str__(self): return f'{self.user} - {self.action} - {self.timestamp}'
