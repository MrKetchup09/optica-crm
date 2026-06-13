from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Appointment
from .forms import AppointmentForm
import json


@login_required
def appointment_list(request):
    branch = request.current_branch or request.user.branch
    appointments = Appointment.objects.select_related('customer', 'branch', 'optometrist')
    if not request.user.can_see_all_branches and branch:
        appointments = appointments.filter(branch=branch)
    view = request.GET.get('view', 'week')
    return render(request, 'appointments/appointment_list.html', {'appointments': appointments, 'view': view})


@login_required
def appointment_create(request):
    initial = {}
    customer_pk = request.GET.get('customer')
    if customer_pk:
        from customers.models import Customer
        initial['customer'] = get_object_or_404(Customer, pk=customer_pk)
    branch = request.current_branch or request.user.branch
    if branch:
        initial['branch'] = branch
    form = AppointmentForm(request.POST or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        appt = form.save(commit=False)
        appt.created_by = request.user
        appt.save()
        messages.success(request, 'Cita creada exitosamente.')
        return redirect('appointments:appointment_list')
    return render(request, 'appointments/appointment_form.html', {'form': form, 'title': 'Nueva Cita'})


@login_required
def appointment_update(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    form = AppointmentForm(request.POST or None, instance=appt)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Cita actualizada.')
        return redirect('appointments:appointment_list')
    return render(request, 'appointments/appointment_form.html', {'form': form, 'title': 'Editar Cita', 'appointment': appt})


@login_required
def appointment_status(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    status = request.POST.get('status')
    if status in dict(Appointment.STATUS_CHOICES):
        appt.status = status
        appt.save()
        messages.success(request, f'Estado actualizado a {appt.get_status_display()}.')
    return redirect('appointments:appointment_list')


@login_required
def calendar_events(request):
    branch = request.current_branch or request.user.branch
    appointments = Appointment.objects.select_related('customer')
    if not request.user.can_see_all_branches and branch:
        appointments = appointments.filter(branch=branch)
    status_colors = {
        'pending': '#f39c12', 'confirmed': '#27ae60',
        'attended': '#2980b9', 'cancelled': '#e74c3c'
    }
    events = []
    for a in appointments:
        from datetime import datetime, timedelta
        start = datetime.combine(a.date, a.time)
        end = start + timedelta(minutes=a.duration_minutes)
        events.append({
            'id': a.pk,
            'title': f'{a.customer.get_full_name()} - {a.reason or "Consulta"}',
            'start': start.isoformat(),
            'end': end.isoformat(),
            'color': status_colors.get(a.status, '#95a5a6'),
            'url': f'/citas/{a.pk}/editar/',
        })
    return JsonResponse(events, safe=False)
