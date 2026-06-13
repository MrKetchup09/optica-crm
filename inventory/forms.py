from django import forms
from .models import Product, Category, StockMovement, StockTransfer


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['code', 'name', 'product_type', 'category', 'description', 'brand',
                  'purchase_price', 'sale_price', 'tax_rate', 'min_stock', 'image', 'is_active']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class StockAdjustForm(forms.Form):
    product = forms.ModelChoiceField(queryset=Product.objects.filter(is_active=True), widget=forms.Select(attrs={'class': 'form-control'}))
    movement_type = forms.ChoiceField(choices=[('in', 'Entrada'), ('out', 'Salida'), ('adjust', 'Ajuste')], widget=forms.Select(attrs={'class': 'form-control'}))
    quantity = forms.IntegerField(min_value=1, widget=forms.NumberInput(attrs={'class': 'form-control'}))
    notes = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}))


class TransferForm(forms.ModelForm):
    class Meta:
        model = StockTransfer
        fields = ['destination_branch', 'product', 'quantity', 'notes']

    def __init__(self, *args, origin_branch=None, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')
        if origin_branch:
            from branches.models import Branch
            self.fields['destination_branch'].queryset = Branch.objects.filter(is_active=True).exclude(pk=origin_branch.pk)
