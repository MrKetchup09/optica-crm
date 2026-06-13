from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum, Count
from datetime import timedelta


@login_required
def index(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)
    branch = request.current_branch or request.user.branch

    from sales.models import Sale
    from customers.models import Customer
    from appointments.models import Appointment
    from inventory.models import BranchStock

    sales_qs = Sale.objects.filter(status=Sale.COMPLETED)
    customers_qs = Customer.objects.filter(is_active=True)
    appts_qs = Appointment.objects.filter(date=today)
    stock_qs = BranchStock.objects.select_related('product', 'branch')

    if not request.user.can_see_all_branches and branch:
        sales_qs = sales_qs.filter(branch=branch)
        customers_qs = customers_qs.filter(branch=branch)
        appts_qs = appts_qs.filter(branch=branch)
        stock_qs = stock_qs.filter(branch=branch)

    # KPIs
    sales_today = sales_qs.filter(created_at__date=today)
    sales_month = sales_qs.filter(created_at__date__gte=month_start)

    context = {
        'sales_today_count': sales_today.count(),
        'sales_today_total': sales_today.aggregate(t=Sum('total'))['t'] or 0,
        'sales_month_total': sales_month.aggregate(t=Sum('total'))['t'] or 0,
        'customers_total': customers_qs.count(),
        'appointments_today': appts_qs.count(),
        'low_stock': stock_qs.filter(quantity__lte=1).count(),  # simplified
        'recent_sales': sales_qs.select_related('customer', 'branch').order_by('-created_at')[:5],
        'today_appointments': appts_qs.select_related('customer', 'optometrist').order_by('time')[:10],
    }
    return render(request, 'dashboard/index.html', context)
