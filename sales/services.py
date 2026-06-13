from django.db import transaction
from django.utils import timezone
from .models import Sale, SaleItem
from inventory.services import adjust_stock
from inventory.models import StockMovement


def generate_sale_number(branch):
    today = timezone.now().strftime('%Y%m%d')
    prefix = f'V{branch.code}-{today}-'
    last = Sale.objects.filter(sale_number__startswith=prefix).order_by('-sale_number').first()
    seq = int(last.sale_number.split('-')[-1]) + 1 if last else 1
    return f'{prefix}{seq:04d}'


def create_sale(customer, branch, seller, items_data, payment_method, discount=0, notes=''):
    """items_data: list of {product, quantity, unit_price, discount_pct, tax_rate}"""
    with transaction.atomic():
        sale = Sale.objects.create(
            sale_number=generate_sale_number(branch),
            customer=customer, branch=branch, seller=seller,
            payment_method=payment_method, discount=discount, notes=notes
        )
        for item in items_data:
            SaleItem.objects.create(sale=sale, **item)
            adjust_stock(item['product'], branch, item['quantity'],
                         StockMovement.SALE, seller, reference=sale.sale_number)
        sale.calculate_totals()
        sale.status = Sale.COMPLETED
        sale.save(update_fields=['status'])
        return sale
