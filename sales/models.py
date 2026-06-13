from django.db import models
from decimal import Decimal
from core.models import TimeStampedModel


class Sale(TimeStampedModel):
    PENDING = 'pending'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'
    STATUS_CHOICES = [(PENDING, 'Pendiente'), (COMPLETED, 'Completada'), (CANCELLED, 'Cancelada')]

    CASH = 'cash'
    CARD = 'card'
    TRANSFER = 'transfer'
    PAYMENT_CHOICES = [(CASH, 'Efectivo'), (CARD, 'Tarjeta'), (TRANSFER, 'Transferencia')]

    sale_number = models.CharField('N° Venta', max_length=20, unique=True)
    customer = models.ForeignKey('customers.Customer', on_delete=models.PROTECT, related_name='sales')
    branch = models.ForeignKey('branches.Branch', on_delete=models.PROTECT, related_name='sales')
    seller = models.ForeignKey('accounts.User', on_delete=models.PROTECT, related_name='sales')
    status = models.CharField('Estado', max_length=20, choices=STATUS_CHOICES, default=PENDING)
    payment_method = models.CharField('Pago', max_length=20, choices=PAYMENT_CHOICES, default=CASH)
    subtotal = models.DecimalField('Subtotal', max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField('Descuento', max_digits=10, decimal_places=2, default=0)
    tax = models.DecimalField('IVA', max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField('Total', max_digits=10, decimal_places=2, default=0)
    notes = models.TextField('Notas', blank=True)
    invoice = models.OneToOneField('billing.Invoice', on_delete=models.SET_NULL, null=True, blank=True, related_name='sale_ref')

    class Meta:
        verbose_name = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering = ['-created_at']

    def __str__(self): return f'Venta {self.sale_number}'

    def calculate_totals(self):
        items = self.items.all()
        subtotal = sum(item.line_total for item in items)
        tax = sum(item.tax_amount for item in items)
        self.subtotal = subtotal
        self.tax = tax
        self.total = subtotal + tax - self.discount
        self.save(update_fields=['subtotal', 'tax', 'total'])


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('inventory.Product', on_delete=models.PROTECT)
    quantity = models.IntegerField('Cantidad', default=1)
    unit_price = models.DecimalField('Precio Unitario', max_digits=10, decimal_places=2)
    discount_pct = models.DecimalField('Desc %', max_digits=5, decimal_places=2, default=0)
    tax_rate = models.DecimalField('IVA %', max_digits=5, decimal_places=2, default=0)

    class Meta:
        verbose_name = 'Ítem de Venta'

    def __str__(self): return f'{self.product.name} x{self.quantity}'

    @property
    def line_total(self):
        base = self.unit_price * self.quantity
        return base * (1 - self.discount_pct / 100)

    @property
    def tax_amount(self):
        return self.line_total * (self.tax_rate / 100)

    @property
    def total_with_tax(self):
        return self.line_total + self.tax_amount
