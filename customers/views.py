from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Customer
from .forms import CustomerForm


@login_required
def customer_list(request):
    q = request.GET.get('q', '')
    customers = Customer.objects.select_related('branch').filter(is_active=True)
    if not request.user.can_see_all_branches and request.user.branch:
        customers = customers.filter(branch=request.user.branch)
    if q:
        customers = customers.filter(Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(doc_number__icontains=q) | Q(phone__icontains=q))
    return render(request, 'customers/customer_list.html', {'customers': customers, 'q': q})


@login_required
def customer_create(request):
    form = CustomerForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        customer = form.save(commit=False)
        if not customer.branch and request.user.branch:
            customer.branch = request.user.branch
        customer.save()
        messages.success(request, 'Cliente creado exitosamente.')
        return redirect('customers:customer_detail', pk=customer.pk)
    return render(request, 'customers/customer_form.html', {'form': form, 'title': 'Nuevo Cliente'})


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    exams = customer.exams.order_by('-date')
    return render(request, 'customers/customer_detail.html', {'customer': customer, 'exams': exams})


@login_required
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Cliente actualizado.')
        return redirect('customers:customer_detail', pk=pk)
    return render(request, 'customers/customer_form.html', {'form': form, 'title': 'Editar Cliente', 'customer': customer})
