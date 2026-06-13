from django.contrib import admin
from .models import VisualExam, ExamAttachment

class ExamAttachmentInline(admin.TabularInline):
    model = ExamAttachment
    extra = 0

@admin.register(VisualExam)
class VisualExamAdmin(admin.ModelAdmin):
    list_display = ['customer', 'date', 'optometrist', 'branch']
    list_filter = ['branch', 'date']
    inlines = [ExamAttachmentInline]
