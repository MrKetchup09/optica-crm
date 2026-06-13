from django import forms
from .models import Appointment


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['customer', 'branch', 'optometrist', 'date', 'time', 'duration_minutes', 'reason', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'reason': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        self.fields['optometrist'].queryset = User.objects.filter(role=User.OPTOMETRIST, is_active=True)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')
        self.fields['optometrist'].required = False
