from django.db import models
from core.models import TimeStampedModel


class VisualExam(TimeStampedModel):
    customer = models.ForeignKey('customers.Customer', on_delete=models.CASCADE, related_name='exams', verbose_name='Cliente')
    optometrist = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='exams', verbose_name='Optometrista')
    branch = models.ForeignKey('branches.Branch', on_delete=models.SET_NULL, null=True, related_name='exams')
    date = models.DateField('Fecha', auto_now_add=True)

    # Ojo Derecho (OD)
    od_sphere = models.DecimalField('OD Esfera', max_digits=5, decimal_places=2, null=True, blank=True)
    od_cylinder = models.DecimalField('OD Cilindro', max_digits=5, decimal_places=2, null=True, blank=True)
    od_axis = models.IntegerField('OD Eje', null=True, blank=True)
    od_add = models.DecimalField('OD ADD', max_digits=5, decimal_places=2, null=True, blank=True)
    od_va_sc = models.CharField('OD AV SC', max_length=20, blank=True)
    od_va_cc = models.CharField('OD AV CC', max_length=20, blank=True)

    # Ojo Izquierdo (OI)
    oi_sphere = models.DecimalField('OI Esfera', max_digits=5, decimal_places=2, null=True, blank=True)
    oi_cylinder = models.DecimalField('OI Cilindro', max_digits=5, decimal_places=2, null=True, blank=True)
    oi_axis = models.IntegerField('OI Eje', null=True, blank=True)
    oi_add = models.DecimalField('OI ADD', max_digits=5, decimal_places=2, null=True, blank=True)
    oi_va_sc = models.CharField('OI AV SC', max_length=20, blank=True)
    oi_va_cc = models.CharField('OI AV CC', max_length=20, blank=True)

    # Diagnóstico
    diagnosis = models.TextField('Diagnóstico', blank=True)
    treatment = models.TextField('Tratamiento', blank=True)
    notes = models.TextField('Observaciones', blank=True)
    next_visit = models.DateField('Próxima visita', null=True, blank=True)

    class Meta:
        verbose_name = 'Examen Visual'
        verbose_name_plural = 'Exámenes Visuales'
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'Examen {self.customer} - {self.date}'


class ExamAttachment(models.Model):
    exam = models.ForeignKey(VisualExam, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField('Archivo', upload_to='exams/%Y/%m/')
    description = models.CharField('Descripción', max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Adjunto - {self.exam}'
