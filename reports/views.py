import io
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Sum, Count
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


@login_required
def report_sales(request):
    from sales.models import Sale
    branch = request.current_branch or request.user.branch
    date_from = request.GET.get('from', timezone.now().date().replace(day=1).isoformat())
    date_to = request.GET.get('to', timezone.now().date().isoformat())

    sales = Sale.objects.filter(
        status=Sale.COMPLETED,
        created_at__date__gte=date_from,
        created_at__date__lte=date_to
    ).select_related('customer', 'branch', 'seller')

    if not request.user.can_see_all_branches and branch:
        sales = sales.filter(branch=branch)

    context = {
        'sales': sales,
        'total': sales.aggregate(t=Sum('total'))['t'] or 0,
        'date_from': date_from,
        'date_to': date_to,
    }
    if request.GET.get('export') == 'excel':
        return export_sales_excel(sales, date_from, date_to)
    return render(request, 'reports/sales.html', context)


def export_sales_excel(sales, date_from, date_to):
    wb = Workbook()
    ws = wb.active
    ws.title = 'Ventas'

    # Header style
    header_fill = PatternFill(start_color='2C3E50', end_color='2C3E50', fill_type='solid')
    header_font = Font(color='FFFFFF', bold=True)

    headers = ['N° Venta', 'Fecha', 'Cliente', 'Sucursal', 'Vendedor', 'Subtotal', 'IVA', 'Descuento', 'Total', 'Pago']
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')

    for row, sale in enumerate(sales, 2):
        ws.cell(row=row, column=1, value=sale.sale_number)
        ws.cell(row=row, column=2, value=sale.created_at.strftime('%d/%m/%Y'))
        ws.cell(row=row, column=3, value=sale.customer.get_full_name())
        ws.cell(row=row, column=4, value=sale.branch.name)
        ws.cell(row=row, column=5, value=sale.seller.get_full_name())
        ws.cell(row=row, column=6, value=float(sale.subtotal))
        ws.cell(row=row, column=7, value=float(sale.tax))
        ws.cell(row=row, column=8, value=float(sale.discount))
        ws.cell(row=row, column=9, value=float(sale.total))
        ws.cell(row=row, column=10, value=sale.get_payment_method_display())

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    response = HttpResponse(buf.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="ventas_{date_from}_{date_to}.xlsx"'
    return response


@login_required
def report_inventory(request):
    from inventory.models import BranchStock, Product
    branch = request.current_branch or request.user.branch
    stocks = BranchStock.objects.select_related('product', 'branch')
    if not request.user.can_see_all_branches and branch:
        stocks = stocks.filter(branch=branch)
    if request.GET.get('export') == 'excel':
        return export_inventory_excel(stocks)
    return render(request, 'reports/inventory.html', {'stocks': stocks})


def export_inventory_excel(stocks):
    wb = Workbook()
    ws = wb.active
    ws.title = 'Inventario'
    headers = ['Código', 'Producto', 'Tipo', 'Marca', 'Sucursal', 'Stock', 'Stock Mínimo', 'P.Venta']
    header_fill = PatternFill(start_color='2C3E50', end_color='2C3E50', fill_type='solid')
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = Font(color='FFFFFF', bold=True)
        cell.fill = header_fill
    for row, s in enumerate(stocks, 2):
        ws.cell(row=row, column=1, value=s.product.code)
        ws.cell(row=row, column=2, value=s.product.name)
        ws.cell(row=row, column=3, value=s.product.get_product_type_display())
        ws.cell(row=row, column=4, value=s.product.brand)
        ws.cell(row=row, column=5, value=s.branch.name)
        ws.cell(row=row, column=6, value=s.quantity)
        ws.cell(row=row, column=7, value=s.product.min_stock)
        ws.cell(row=row, column=8, value=float(s.product.sale_price))
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    response = HttpResponse(buf.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="inventario.xlsx"'
    return response
