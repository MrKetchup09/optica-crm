from django import forms
from .models import VisualExam, ExamAttachment


class VisualExamForm(forms.ModelForm):
    class Meta:
        model = VisualExam
        fields = [
            'customer', 'optometrist', 'branch',
            'od_sphere', 'od_cylinder', 'od_axis', 'od_add', 'od_va_sc', 'od_va_cc',
            'oi_sphere', 'oi_cylinder', 'oi_axis', 'oi_add', 'oi_va_sc', 'oi_va_cc',
            'diagnosis', 'treatment', 'notes', 'next_visit'
        ]
        widgets = {
            'next_visit': forms.DateInput(attrs={'type': 'date'}),
            'diagnosis': forms.Textarea(attrs={'rows': 3}),
            'treatment': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        self.fields['optometrist'].queryset = User.objects.filter(
            role__in=[User.OPTOMETRIST, User.SUPER_ADMIN, User.ADMIN_GENERAL, User.ADMIN_BRANCH],
            is_active=True
        )
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')
            field.required = False
        self.fields['customer'].required = True


class ExamAttachmentForm(forms.ModelForm):
    class Meta:
        model = ExamAttachment
        fields = ['file', 'description']
        widgets = {'description': forms.TextInput(attrs={'class': 'form-control'})}
