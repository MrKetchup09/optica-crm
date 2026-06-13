from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Product, BranchStock, StockMovement, StockTransfer
from .forms import ProductForm, StockAdjustForm, TransferForm
from .services import adjust_stock, process_transfer


@login_required
def product_list(request):
    q = request.GET.get('q', '')
    products = Product.objects.filter(is_active=True).prefetch_related('branch_stocks')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(code__icontains=q) | Q(brand__icontains=q))
    return render(request, 'inventory/product_list.html', {'products': products, 'q': q})


@login_required
def product_create(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Producto creado exitosamente.')
        return redirect('inventory:product_list')
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Nuevo Producto'})


@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Producto actualizado.')
        return redirect('inventory:product_list')
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Editar Producto', 'product': product})


@login_required
def stock_adjust(request):
    branch = request.current_branch or request.user.branch
    if not branch:
        messages.error(request, 'Debe tener una sucursal asignada.')
        return redirect('inventory:product_list')
    form = StockAdjustForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            adjust_stock(
                product=form.cleaned_data['product'],
                branch=branch,
                quantity=form.cleaned_data['quantity'],
                movement_type=form.cleaned_data['movement_type'],
                user=request.user,
                notes=form.cleaned_data.get('notes', '')
            )
            messages.success(request, 'Stock ajustado exitosamente.')
            return redirect('inventory:kardex')
        except ValueError as e:
            messages.error(request, str(e))
    return render(request, 'inventory/stock_adjust.html', {'form': form, 'branch': branch})


@login_required
def kardex(request):
    branch = request.current_branch or request.user.branch
    movements = StockMovement.objects.select_related('product', 'branch', 'user')
    if branch and not request.user.can_see_all_branches:
        movements = movements.filter(branch=branch)
    product_filter = request.GET.get('product')
    if product_filter:
        movements = movements.filter(product_id=product_filter)
    movements = movements[:200]
    products = Product.objects.filter(is_active=True)
    return render(request, 'inventory/kardex.html', {'movements': movements, 'products': products, 'selected_product': product_filter})


@login_required
def transfer_list(request):
    transfers = StockTransfer.objects.select_related('origin_branch', 'destination_branch', 'product')
    if not request.user.can_see_all_branches and request.user.branch:
        from django.db.models import Q
        transfers = transfers.filter(Q(origin_branch=request.user.branch) | Q(destination_branch=request.user.branch))
    return render(request, 'inventory/transfer_list.html', {'transfers': transfers})


@login_required
def transfer_create(request):
    branch = request.current_branch or request.user.branch
    form = TransferForm(request.POST or None, origin_branch=branch)
    if request.method == 'POST' and form.is_valid():
        transfer = form.save(commit=False)
        transfer.origin_branch = branch
        transfer.requested_by = request.user
        transfer.save()
        messages.success(request, 'Solicitud de transferencia creada.')
        return redirect('inventory:transfer_list')
    return render(request, 'inventory/transfer_form.html', {'form': form, 'branch': branch})


@login_required
def transfer_action(request, pk, action):
    transfer = get_object_or_404(StockTransfer, pk=pk)
    try:
        process_transfer(transfer, action, request.user)
        messages.success(request, f'Transferencia {action} exitosamente.')
    except ValueError as e:
        messages.error(request, str(e))
    return redirect('inventory:transfer_list')
