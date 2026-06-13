from django.db import models
from core.models import TimeStampedModel


class Invoice(TimeStampedModel):
    invoice_number = models.CharField('N° Factura', max_length=20, unique=True)
    sale = models.ForeignKey('sales.Sale', on_delete=models.PROTECT, related_name='invoices')
    customer = models.ForeignKey('customers.Customer', on_delete=models.PROTECT, related_name='invoices')
    branch = models.ForeignKey('branches.Branch', on_delete=models.PROTECT, related_name='invoices')
    issued_by = models.ForeignKey('accounts.User', on_delete=models.PROTECT, related_name='invoices')
    subtotal = models.DecimalField('Subtotal', max_digits=10, decimal_places=2)
    discount = models.DecimalField('Descuento', max_digits=10, decimal_places=2, default=0)
    tax = models.DecimalField('IVA', max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField('Total', max_digits=10, decimal_places=2)
    pdf_file = models.FileField('PDF', upload_to='invoices/%Y/%m/', null=True, blank=True)
    qr_code = models.ImageField('QR', upload_to='qr/', null=True, blank=True)
    notes = models.TextField('Notas', blank=True)
    is_void = models.BooleanField('Anulada', default=False)

    class Meta:
        verbose_name = 'Factura'
        verbose_name_plural = 'Facturas'
        ordering = ['-created_at']

    def __str__(self): return f'Factura {self.invoice_number}'
