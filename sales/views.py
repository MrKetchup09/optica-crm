import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q
from .models import Sale
from .services import create_sale
from customers.models import Customer
from inventory.models import Product, BranchStock


@login_required
def sale_list(request):
    sales = Sale.objects.select_related('customer', 'branch', 'seller')
    branch = request.current_branch or request.user.branch
    if not request.user.can_see_all_branches and branch:
        sales = sales.filter(branch=branch)
    return render(request, 'sales/sale_list.html', {'sales': sales[:100]})


@login_required
def pos(request):
    """Point of Sale view"""
    branch = request.current_branch or request.user.branch
    if not branch:
        messages.error(request, 'Debe tener una sucursal asignada para realizar ventas.')
        return redirect('dashboard:index')
    products = Product.objects.filter(is_active=True)
    return render(request, 'sales/pos.html', {'branch': branch, 'products': products})


@login_required
def sale_create(request):
    if request.method != 'POST':
        return redirect('sales:pos')
    branch = request.current_branch or request.user.branch
    try:
        data = json.loads(request.body)
        customer = get_object_or_404(Customer, pk=data['customer_id'])
        items_data = []
        for item in data['items']:
            product = get_object_or_404(Product, pk=item['product_id'])
            items_data.append({
                'product': product,
                'quantity': int(item['quantity']),
                'unit_price': product.sale_price,
                'discount_pct': float(item.get('discount_pct', 0)),
                'tax_rate': float(product.tax_rate),
            })
        sale = create_sale(
            customer=customer, branch=branch, seller=request.user,
            items_data=items_data, payment_method=data.get('payment_method', 'cash'),
            discount=float(data.get('discount', 0)), notes=data.get('notes', '')
        )
        return JsonResponse({'success': True, 'sale_id': sale.pk, 'sale_number': sale.sale_number})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
def sale_detail(request, pk):
    sale = get_object_or_404(Sale.objects.select_related('customer', 'branch', 'seller').prefetch_related('items__product'), pk=pk)
    return render(request, 'sales/sale_detail.html', {'sale': sale})


@login_required
def customer_search_api(request):
    q = request.GET.get('q', '')
    if len(q) < 2:
        return JsonResponse({'results': []})
    customers = Customer.objects.filter(
        Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(doc_number__icontains=q),
        is_active=True
    )[:10]
    return JsonResponse({'results': [{'id': c.pk, 'text': str(c), 'phone': c.phone} for c in customers]})


@login_required
def product_search_api(request):
    q = request.GET.get('q', '')
    branch = request.current_branch or request.user.branch
    products = Product.objects.filter(is_active=True)
    if q:
        products = products.filter(Q(name__icontains=q) | Q(code__icontains=q))
    results = []
    for p in products[:20]:
        stock = 0
        if branch:
            bs = BranchStock.objects.filter(product=p, branch=branch).first()
            stock = bs.quantity if bs else 0
        results.append({'id': p.pk, 'code': p.code, 'name': p.name, 'price': str(p.sale_price), 'tax_rate': str(p.tax_rate), 'stock': stock})
    return JsonResponse({'results': results})
