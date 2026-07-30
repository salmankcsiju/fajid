from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from accounts.mixins import AdminRequiredMixin
from employees.models import Employee, Designation, Site
from employees.forms import EmployeeForm, DesignationForm, SiteForm
from activity_logs.utils import log_activity

class EmployeeListView(AdminRequiredMixin, View):
    template_name = 'employees/list.html'

    def get(self, request):
        queryset = Employee.objects.filter(is_deleted=False).select_related('designation', 'site').annotate(
            active_assets=Count('assignments', filter=Q(assignments__assignment_status='Active'))
        ).order_by('full_name')

        query = request.GET.get('q', '').strip()
        designation_id = request.GET.get('designation', '').strip()
        site_id = request.GET.get('site', '').strip()

        if query:
            queryset = queryset.filter(
                Q(employee_id__icontains=query) |
                Q(full_name__icontains=query) |
                Q(phone_number__icontains=query)
            )

        if designation_id:
            queryset = queryset.filter(designation_id=designation_id)
        if site_id:
            queryset = queryset.filter(site_id=site_id)

        paginator = Paginator(queryset, 15)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'page_obj': page_obj,
            'query': query,
            'designation_id': designation_id,
            'site_id': site_id,
            'designations': Designation.objects.filter(is_active=True),
            'sites': Site.objects.filter(is_active=True),
        }
        return render(request, self.template_name, context)

class EmployeeDetailView(AdminRequiredMixin, View):
    template_name = 'employees/detail.html'

    def get(self, request, pk):
        employee = get_object_or_404(Employee.objects.select_related('designation', 'site'), pk=pk, is_deleted=False)
        assignments = employee.assignments.select_related('asset', 'asset__category', 'assigned_by').all()

        current_assignments = assignments.filter(assignment_status='Active')
        past_assignments = assignments.exclude(assignment_status='Active')

        stats = {
            'currently_assigned': current_assignments.count(),
            'returned': assignments.filter(assignment_status='Returned').count(),
            'transferred': assignments.filter(assignment_status='Transferred').count(),
        }

        context = {
            'employee': employee,
            'current_assignments': current_assignments,
            'past_assignments': past_assignments,
            'stats': stats,
        }
        return render(request, self.template_name, context)

class EmployeeCreateView(AdminRequiredMixin, View):
    template_name = 'employees/form.html'

    def get(self, request):
        form = EmployeeForm()
        return render(request, self.template_name, {'form': form, 'title': 'Add New Employee'})

    def post(self, request):
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            employee = form.save()
            log_activity(
                user=request.user,
                action_type='CREATE',
                object_type='Employee',
                object_id=employee.id,
                object_repr=str(employee),
                description=f"Created employee '{employee.full_name}' ({employee.employee_id}).",
                request=request
            )
            messages.success(request, f"Employee '{employee.full_name}' added successfully!")
            return redirect('employees:detail', pk=employee.pk)
        return render(request, self.template_name, {'form': form, 'title': 'Add New Employee'})

class EmployeeUpdateView(AdminRequiredMixin, View):
    template_name = 'employees/form.html'

    def get(self, request, pk):
        employee = get_object_or_404(Employee, pk=pk, is_deleted=False)
        form = EmployeeForm(instance=employee)
        return render(request, self.template_name, {'form': form, 'title': f"Edit Employee: {employee.full_name}"})

    def post(self, request, pk):
        employee = get_object_or_404(Employee, pk=pk, is_deleted=False)
        form = EmployeeForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            updated_emp = form.save()
            log_activity(
                user=request.user,
                action_type='UPDATE',
                object_type='Employee',
                object_id=updated_emp.id,
                object_repr=str(updated_emp),
                description=f"Updated details for employee '{updated_emp.full_name}'.",
                request=request
            )
            messages.success(request, f"Employee '{updated_emp.full_name}' updated successfully!")
            return redirect('employees:detail', pk=updated_emp.pk)
        return render(request, self.template_name, {'form': form, 'title': f"Edit Employee: {employee.full_name}"})

class EmployeeDeleteView(AdminRequiredMixin, View):
    template_name = 'employees/confirm_delete.html'

    def get(self, request, pk):
        employee = get_object_or_404(Employee, pk=pk, is_deleted=False)
        return render(request, self.template_name, {'employee': employee})

    def post(self, request, pk):
        employee = get_object_or_404(Employee, pk=pk, is_deleted=False)
        if employee.active_assigned_assets_count() > 0:
            messages.error(request, f"Cannot delete employee '{employee.full_name}' because they currently have active asset assignments. Return or transfer their assets first.")
            return redirect('employees:detail', pk=employee.pk)

        employee.soft_delete(user=request.user)
        log_activity(
            user=request.user,
            action_type='DELETE',
            object_type='Employee',
            object_id=employee.id,
            object_repr=str(employee),
            description=f"Soft-deleted employee '{employee.full_name}' ({employee.employee_id}).",
            request=request
        )
        messages.success(request, f"Employee '{employee.full_name}' has been deleted.")
        return redirect('employees:list')

# Master Data Views for Designation
class DesignationListView(AdminRequiredMixin, View):
    template_name = 'master_data/designations_list.html'
    def get(self, request):
        designations = Designation.objects.all()
        return render(request, self.template_name, {'designations': designations})

class DesignationCreateView(AdminRequiredMixin, View):
    template_name = 'master_data/designation_form.html'
    def get(self, request):
        form = DesignationForm()
        return render(request, self.template_name, {'form': form, 'title': 'Add Designation'})
    def post(self, request):
        form = DesignationForm(request.POST)
        if form.is_valid():
            d = form.save()
            messages.success(request, f"Designation '{d.name}' created successfully.")
            return redirect('employees:designations_list')
        return render(request, self.template_name, {'form': form, 'title': 'Add Designation'})

class DesignationUpdateView(AdminRequiredMixin, View):
    template_name = 'master_data/designation_form.html'
    def get(self, request, pk):
        d = get_object_or_404(Designation, pk=pk)
        form = DesignationForm(instance=d)
        return render(request, self.template_name, {'form': form, 'title': f"Edit Designation: {d.name}"})
    def post(self, request, pk):
        d = get_object_or_404(Designation, pk=pk)
        form = DesignationForm(request.POST, instance=d)
        if form.is_valid():
            d = form.save()
            messages.success(request, f"Designation '{d.name}' updated.")
            return redirect('employees:designations_list')
        return render(request, self.template_name, {'form': form, 'title': f"Edit Designation: {d.name}"})

# Master Data Views for Site
class SiteListView(AdminRequiredMixin, View):
    template_name = 'master_data/sites_list.html'
    def get(self, request):
        sites = Site.objects.all()
        return render(request, self.template_name, {'sites': sites})

class SiteCreateView(AdminRequiredMixin, View):
    template_name = 'master_data/site_form.html'
    def get(self, request):
        form = SiteForm()
        return render(request, self.template_name, {'form': form, 'title': 'Add Workplace Site'})
    def post(self, request):
        form = SiteForm(request.POST)
        if form.is_valid():
            s = form.save()
            messages.success(request, f"Site '{s.name}' created successfully.")
            return redirect('employees:sites_list')
        return render(request, self.template_name, {'form': form, 'title': 'Add Workplace Site'})

class SiteUpdateView(AdminRequiredMixin, View):
    template_name = 'master_data/site_form.html'
    def get(self, request, pk):
        s = get_object_or_404(Site, pk=pk)
        form = SiteForm(instance=s)
        return render(request, self.template_name, {'form': form, 'title': f"Edit Site: {s.name}"})
    def post(self, request, pk):
        s = get_object_or_404(Site, pk=pk)
        form = SiteForm(request.POST, instance=s)
        if form.is_valid():
            s = form.save()
            messages.success(request, f"Site '{s.name}' updated.")
            return redirect('employees:sites_list')
        return render(request, self.template_name, {'form': form, 'title': f"Edit Site: {s.name}"})
