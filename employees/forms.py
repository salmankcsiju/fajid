from django import forms
from employees.models import Employee, Designation, Site

class DesignationForm(forms.ModelForm):
    class Meta:
        model = Designation
        fields = ['name', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Senior Engineer, Manager'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class SiteForm(forms.ModelForm):
    class Meta:
        model = Site
        fields = ['name', 'location_address', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. HQ Building, Site Alpha'}),
            'location_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Address / City'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class EmployeeForm(forms.ModelForm):
    designation = forms.ModelChoiceField(
        queryset=Designation.objects.filter(is_active=True),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label="Select Designation"
    )

    site = forms.ModelChoiceField(
        queryset=Site.objects.filter(is_active=True),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label="Select Workplace Site"
    )

    class Meta:
        model = Employee
        fields = ['employee_id', 'full_name', 'designation', 'site', 'phone_number', 'profile_photo']
        widgets = {
            'employee_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. EMP-1001'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter full name'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter phone number'}),
            'profile_photo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*', 'id': 'profile-photo-input'}),
        }

    def clean_employee_id(self):
        emp_id = self.cleaned_data.get('employee_id')
        if emp_id:
            emp_id = emp_id.strip()
            qs = Employee.objects.filter(employee_id__iexact=emp_id, is_deleted=False)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(f"An employee with ID '{emp_id}' already exists.")
        return emp_id
