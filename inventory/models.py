from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from core.models import TimeStampedModel


class Category(models.Model):
    name = models.CharField('Nombre', max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'

    def __str__(self): return self.name


class Product(TimeStampedModel):
    FRAMES = 'frames'
    LENSES = 'lenses'
    ACCESSORIES = 'accessories'
    TYPE_CHOICES = [(FRAMES, 'Monturas'), (LENSES, 'Lentes'), (ACCESSORIES, 'Accesorios')]

    code = models.CharField('Código', max_length=50, unique=True)
    name = models.CharField('Nombre', max_length=200)
    product_type = models.CharField('Tipo', max_length=20, choices=TYPE_CHOICES, default=ACCESSORIES)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField('Descripción', blank=True)
    brand = models.CharField('Marca', max_length=100, blank=True)
    purchase_price = models.DecimalField('Precio Compra', max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    sale_price = models.DecimalField('Precio Venta', max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    tax_rate = models.DecimalField('IVA %', max_digits=5, decimal_places=2, default=15)
    min_stock = models.IntegerField('Stock Mínimo', default=5)
    image = models.ImageField('Imagen', upload_to='products/', null=True, blank=True)
    is_active = models.BooleanField('Activo', default=True)

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['name']

    def __str__(self): return f'{self.code} - {self.name}'


class BranchStock(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='branch_stocks')
    branch = models.ForeignKey('branches.Branch', on_delete=models.CASCADE, related_name='stocks')
    quantity = models.IntegerField('Cantidad', default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['product', 'branch']
        verbose_name = 'Stock por Sucursal'

    def __str__(self): return f'{self.product.name} @ {self.branch.name}: {self.quantity}'

    @property
    def is_low(self): return self.quantity <= self.product.min_stock


class StockMovement(TimeStampedModel):
    IN = 'in'
    OUT = 'out'
    ADJUST = 'adjust'
    TRANSFER_OUT = 'transfer_out'
    TRANSFER_IN = 'transfer_in'
    SALE = 'sale'
    TYPE_CHOICES = [
        (IN, 'Entrada'), (OUT, 'Salida'), (ADJUST, 'Ajuste'),
        (TRANSFER_OUT, 'Transferencia Salida'), (TRANSFER_IN, 'Transferencia Entrada'), (SALE, 'Venta')
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='movements')
    branch = models.ForeignKey('branches.Branch', on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField('Tipo', max_length=20, choices=TYPE_CHOICES)
    quantity = models.IntegerField('Cantidad')
    quantity_before = models.IntegerField('Cantidad Anterior', default=0)
    quantity_after = models.IntegerField('Cantidad Posterior', default=0)
    reference = models.CharField('Referencia', max_length=100, blank=True)
    notes = models.TextField('Notas', blank=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Movimiento'
        verbose_name_plural = 'Movimientos'
        ordering = ['-created_at']

    def __str__(self): return f'{self.get_movement_type_display()} - {self.product.name} ({self.quantity})'


class StockTransfer(TimeStampedModel):
    PENDING = 'pending'
    APPROVED = 'approved'
    SENT = 'sent'
    RECEIVED = 'received'
    CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (PENDING, 'Pendiente'), (APPROVED, 'Aprobada'), (SENT, 'Enviada'),
        (RECEIVED, 'Recibida'), (CANCELLED, 'Cancelada')
    ]

    origin_branch = models.ForeignKey('branches.Branch', on_delete=models.CASCADE, related_name='transfers_out')
    destination_branch = models.ForeignKey('branches.Branch', on_delete=models.CASCADE, related_name='transfers_in')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField('Cantidad')
    status = models.CharField('Estado', max_length=20, choices=STATUS_CHOICES, default=PENDING)
    requested_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='transfers_requested')
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='transfers_approved')
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Transferencia'
        verbose_name_plural = 'Transferencias'
        ordering = ['-created_at']

    def __str__(self): return f'Transferencia {self.product.name}: {self.origin_branch} → {self.destination_branch}'
