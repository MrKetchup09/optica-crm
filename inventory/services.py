from django.db import transaction
from .models import BranchStock, StockMovement, StockTransfer


def adjust_stock(product, branch, quantity, movement_type, user, reference='', notes=''):
    """Adjust stock for a product in a branch, creating a movement record."""
    with transaction.atomic():
        stock, _ = BranchStock.objects.select_for_update().get_or_create(
            product=product, branch=branch, defaults={'quantity': 0}
        )
        before = stock.quantity
        if movement_type in [StockMovement.IN, StockMovement.TRANSFER_IN]:
            stock.quantity += quantity
        elif movement_type in [StockMovement.OUT, StockMovement.SALE, StockMovement.TRANSFER_OUT]:
            if stock.quantity < quantity:
                raise ValueError(f'Stock insuficiente: disponible {stock.quantity}, requerido {quantity}')
            stock.quantity -= quantity
        else:  # ADJUST
            stock.quantity = quantity
        stock.save()
        StockMovement.objects.create(
            product=product, branch=branch, movement_type=movement_type,
            quantity=quantity, quantity_before=before, quantity_after=stock.quantity,
            reference=reference, notes=notes, user=user
        )
        return stock


def process_transfer(transfer, action, user):
    """Process a transfer state change."""
    with transaction.atomic():
        if action == 'approve' and transfer.status == StockTransfer.PENDING:
            transfer.status = StockTransfer.APPROVED
            transfer.approved_by = user
        elif action == 'send' and transfer.status == StockTransfer.APPROVED:
            adjust_stock(transfer.product, transfer.origin_branch,
                         transfer.quantity, StockMovement.TRANSFER_OUT, user,
                         reference=f'TRF-{transfer.pk}')
            transfer.status = StockTransfer.SENT
        elif action == 'receive' and transfer.status == StockTransfer.SENT:
            adjust_stock(transfer.product, transfer.destination_branch,
                         transfer.quantity, StockMovement.TRANSFER_IN, user,
                         reference=f'TRF-{transfer.pk}')
            transfer.status = StockTransfer.RECEIVED
        elif action == 'cancel' and transfer.status in [StockTransfer.PENDING, StockTransfer.APPROVED]:
            transfer.status = StockTransfer.CANCELLED
        else:
            raise ValueError('Acción no válida para el estado actual.')
        transfer.save()
        return transfer
