from django.shortcuts import render
from django.views import View
from django.core.paginator import Paginator
from django.db.models import Q
from accounts.mixins import AdminRequiredMixin
from activity_logs.models import ActivityLog

class ActivityLogListView(AdminRequiredMixin, View):
    template_name = 'activity_logs/list.html'

    def get(self, request):
        queryset = ActivityLog.objects.select_related('user').all()

        query = request.GET.get('q', '').strip()
        action_type = request.GET.get('action_type', '').strip()
        object_type = request.GET.get('object_type', '').strip()
        date_from = request.GET.get('date_from', '').strip()
        date_to = request.GET.get('date_to', '').strip()

        if query:
            queryset = queryset.filter(
                Q(description__icontains=query) |
                Q(object_representation__icontains=query) |
                Q(user__username__icontains=query) |
                Q(ip_address__icontains=query)
            )

        if action_type:
            queryset = queryset.filter(action_type=action_type)

        if object_type:
            queryset = queryset.filter(object_type__icontains=object_type)

        if date_from:
            queryset = queryset.filter(created_at__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(created_at__date__lte=date_to)

        paginator = Paginator(queryset, 25)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        action_choices = ActivityLog.ACTION_CHOICES

        context = {
            'page_obj': page_obj,
            'query': query,
            'action_type': action_type,
            'object_type': object_type,
            'date_from': date_from,
            'date_to': date_to,
            'action_choices': action_choices,
        }
        return render(request, self.template_name, context)
