from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Branch
from .forms import BranchForm


def branch_required(func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_admin_general:
            messages.error(request, 'Sin permisos para esta acción.')
            return redirect('dashboard:index')
        return func(request, *args, **kwargs)
    wrapper.__name__ = func.__name__
    return login_required(wrapper)


@branch_required
def branch_list(request):
    branches = Branch.objects.all()
    return render(request, 'branches/branch_list.html', {'branches': branches})


@branch_required
def branch_create(request):
    form = BranchForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Sucursal creada exitosamente.')
        return redirect('branches:branch_list')
    return render(request, 'branches/branch_form.html', {'form': form, 'title': 'Nueva Sucursal'})


@branch_required
def branch_update(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    form = BranchForm(request.POST or None, instance=branch)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Sucursal actualizada.')
        return redirect('branches:branch_list')
    return render(request, 'branches/branch_form.html', {'form': form, 'title': 'Editar Sucursal', 'branch': branch})


@branch_required
def branch_toggle(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    branch.is_active = not branch.is_active
    branch.save()
    status = 'activada' if branch.is_active else 'desactivada'
    messages.success(request, f'Sucursal {status}.')
    return redirect('branches:branch_list')
