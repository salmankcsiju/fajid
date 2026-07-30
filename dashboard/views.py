from django.shortcuts import render
from django.views import View
from django.core.paginator import Paginator
from django.db.models import Q, Count
from accounts.mixins import AdminRequiredMixin
from employees.models import Employee, Designation, Site

class DashboardIndexView(AdminRequiredMixin, View):
    template_name = 'dashboard/index.html'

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
