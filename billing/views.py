from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.contrib import messages
from .models import Invoice
from .services import create_invoice
from sales.models import Sale


@login_required
def invoice_list(request):
    invoices = Invoice.objects.select_related('customer', 'branch', 'sale').filter(is_void=False)
    if not request.user.can_see_all_branches and request.user.branch:
        invoices = invoices.filter(branch=request.user.branch)
    return render(request, 'billing/invoice_list.html', {'invoices': invoices[:100]})


@login_required
def generate_invoice(request, sale_pk):
    sale = get_object_or_404(Sale, pk=sale_pk)
    if hasattr(sale, 'invoices') and sale.invoices.filter(is_void=False).exists():
        existing = sale.invoices.filter(is_void=False).first()
        messages.info(request, f'Ya existe la factura {existing.invoice_number}.')
        return redirect('billing:invoice_detail', pk=existing.pk)
    invoice = create_invoice(sale)
    messages.success(request, f'Factura {invoice.invoice_number} generada.')
    return redirect('billing:invoice_detail', pk=invoice.pk)


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related('customer', 'branch', 'sale', 'issued_by'), pk=pk)
    return render(request, 'billing/invoice_detail.html', {'invoice': invoice})


@login_required
def invoice_pdf(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if not invoice.pdf_file:
        raise Http404('PDF no disponible')
    return FileResponse(invoice.pdf_file.open(), content_type='application/pdf',
                        as_attachment=False, filename=f'factura_{invoice.invoice_number}.pdf')
