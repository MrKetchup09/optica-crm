from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import VisualExam, ExamAttachment
from .forms import VisualExamForm, ExamAttachmentForm
from customers.models import Customer


@login_required
def exam_create(request, customer_pk):
    customer = get_object_or_404(Customer, pk=customer_pk)
    form = VisualExamForm(request.POST or None, initial={'customer': customer, 'branch': request.user.branch, 'optometrist': request.user})
    if request.method == 'POST' and form.is_valid():
        exam = form.save(commit=False)
        exam.customer = customer
        if not exam.branch:
            exam.branch = request.user.branch
        exam.save()
        # Handle file uploads
        for f in request.FILES.getlist('attachments'):
            ExamAttachment.objects.create(exam=exam, file=f)
        messages.success(request, 'Examen registrado correctamente.')
        return redirect('customers:customer_detail', pk=customer_pk)
    return render(request, 'optometry/exam_form.html', {'form': form, 'customer': customer})


@login_required
def exam_detail(request, pk):
    exam = get_object_or_404(VisualExam.objects.select_related('customer', 'optometrist', 'branch'), pk=pk)
    return render(request, 'optometry/exam_detail.html', {'exam': exam})
