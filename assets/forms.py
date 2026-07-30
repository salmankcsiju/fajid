from django import forms
from assets.models import Asset, AssetCategory
from employees.models import Employee

class AssetForm(forms.ModelForm):
    class Meta:
        model = Asset
        fields = [
            'asset_code', 'asset_name', 'category', 'brand_name', 'model_name', 
            'serial_number', 'barcode', 'purchase_date', 
            'purchase_price', 'vendor', 'warranty_expiry_date', 
            'current_status', 'condition', 'location', 'description', 
            'notes', 'asset_image'
        ]
        widgets = {
            'asset_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. FAJ-LAP-0001'}),
            'asset_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Dell Latitude 5420'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'brand_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Dell, Apple, Lenovo'}),
            'model_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Latitude 5420'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'SN / IMEI'}),
            'barcode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Barcode'}),
            'purchase_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'vendor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Supplier / Vendor'}),
            'warranty_expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'current_status': forms.Select(attrs={'class': 'form-select'}),
            'condition': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Main Office'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'asset_image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = AssetCategory.objects.filter(is_active=True)

    def clean_asset_code(self):
        code = self.cleaned_data.get('asset_code')
        if code:
            code = code.strip()
            qs = Asset.objects.filter(asset_code__iexact=code, is_deleted=False)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(f"An asset with code '{code}' already exists.")
        return code

class AssetAssignForm(forms.Form):
    employee = forms.ModelChoiceField(
        queryset=Employee.objects.filter(is_deleted=False),
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label="Select Employee"
    )

    expected_return_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    condition_at_assignment = forms.ChoiceField(
        choices=Asset.CONDITION_CHOICES,
        initial='Good',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    assignment_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes about this assignment...'})
    )

class AssetReturnForm(forms.Form):
    returned_date = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'})
    )
    condition_at_return = forms.ChoiceField(
        choices=Asset.CONDITION_CHOICES,
        initial='Good',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    next_status = forms.ChoiceField(
        choices=[
            ('Available', 'Available'),
            ('Damaged', 'Damaged'),
            ('Under Maintenance', 'Under Maintenance'),
            ('Lost', 'Lost'),
            ('Retired', 'Retired'),
        ],
        initial='Available',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    return_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Return remarks...'})
    )

class AssetTransferForm(forms.Form):
    target_employee = forms.ModelChoiceField(
        queryset=Employee.objects.filter(is_deleted=False),
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label="Select Target Employee"
    )

    expected_return_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    condition_at_transfer = forms.ChoiceField(
        choices=Asset.CONDITION_CHOICES,
        initial='Good',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    transfer_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Transfer reasons...'})
    )

class AssetCategoryForm(forms.ModelForm):
    class Meta:
        model = AssetCategory
        fields = ['name', 'code', 'description', 'icon', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Laptop'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. LAP'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'icon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'bi-laptop'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
