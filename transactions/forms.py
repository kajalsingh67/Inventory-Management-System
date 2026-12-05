from django import forms
from django.forms import inlineformset_factory

from transactions.models import Purchase, PurchaseItem, Sale, SaleItem


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = [
            "supplier", "warehouse", "purchase_date",
            "payment_method", "amount_paid", "notes"
        ]
        widgets = {
            "supplier": forms.Select(attrs={"class": "form-select"}),
            "warehouse": forms.Select(attrs={"class": "form-select"}),
            "purchase_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "payment_method": forms.TextInput(attrs={"class": "form-control"}),
            "amount_paid": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class PurchaseItemForm(forms.ModelForm):
    class Meta:
        model = PurchaseItem
        fields = ["product", "quantity", "unit_price", "discount", "tax_rate"]
        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "unit_price": forms.NumberInput(attrs={"class": "form-control", "min": "0.01", "step": "0.01"}),
            "discount": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
            "tax_rate": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
        }


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = [
            "customer", "warehouse", "sale_date",
            "payment_method", "amount_paid", "notes"
        ]
        widgets = {
            "customer": forms.Select(attrs={"class": "form-select"}),
            "warehouse": forms.Select(attrs={"class": "form-select"}),
            "sale_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "payment_method": forms.TextInput(attrs={"class": "form-control"}),
            "amount_paid": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class SaleItemForm(forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = ["product", "quantity", "unit_price", "discount", "tax_rate"]
        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "unit_price": forms.NumberInput(attrs={"class": "form-control", "min": "0.01", "step": "0.01"}),
            "discount": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
            "tax_rate": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
        }


PurchaseItemFormSet = inlineformset_factory(
    Purchase,
    PurchaseItem,
    form=PurchaseItemForm,
    extra=1,
    can_delete=True,
)

SaleItemFormSet = inlineformset_factory(
    Sale,
    SaleItem,
    form=SaleItemForm,
    extra=1,
    can_delete=True,
)
