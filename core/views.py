import os
from django.shortcuts import render
from django.views import View
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.db.models import Q
from accounts.mixins import AdminRequiredMixin
from core.models import ApplicationVersion
from employees.models import Employee
from assets.models import Asset

class ServiceWorkerServeView(View):
    def get(self, request):
        sw_path = os.path.join(settings.BASE_DIR, 'static', 'service-worker.js')
        if os.path.exists(sw_path):
            with open(sw_path, 'r', encoding='utf-8') as f:
                content = f.read()
            response = HttpResponse(content, content_type='application/javascript')
            response['Service-Worker-Allowed'] = '/'
            return response
        return HttpResponse('// Service worker not found', content_type='application/javascript', status=404)

class ManifestServeView(View):
    def get(self, request):
        manifest_path = os.path.join(settings.BASE_DIR, 'static', 'manifest.json')
        if os.path.exists(manifest_path):
            with open(manifest_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return HttpResponse(content, content_type='application/manifest+json')
        return HttpResponse('{}', content_type='application/json', status=404)

class OfflineView(View):
    template_name = 'core/offline.html'

    def get(self, request):
        return render(request, self.template_name)

class PwaVersionApiView(View):
    def get(self, request):
        current_version = ApplicationVersion.objects.filter(is_current=True).first()
        version_str = current_version.version if current_version else '1.0.0'
        release_name = current_version.release_name if current_version else 'Initial Release'
        return JsonResponse({
            'version': version_str,
            'release_name': release_name,
            'status': 'active'
        })

class GlobalSearchView(AdminRequiredMixin, View):
    def get(self, request):
        query = request.GET.get('q', '').strip()
        is_json = request.GET.get('format') == 'json' or request.headers.get('x-requested-with') == 'XMLHttpRequest'

        if not query:
            if is_json:
                return JsonResponse({'results': []})
            return render(request, 'core/search_results.html', {'query': query, 'employees': [], 'assets': []})

        employees = Employee.objects.filter(
            is_deleted=False
        ).filter(
            Q(employee_id__icontains=query) |
            Q(full_name__icontains=query) |
            Q(phone_number__icontains=query)
        )[:10]

        assets = Asset.objects.filter(
            is_deleted=False
        ).filter(
            Q(asset_code__icontains=query) |
            Q(asset_name__icontains=query) |
            Q(serial_number__icontains=query) |
            Q(barcode__icontains=query) |
            Q(category__name__icontains=query)
        ).select_related('category')[:10]

        if is_json:
            results = []
            for emp in employees:
                results.append({
                    'type': 'Employee',
                    'title': f"{emp.full_name} ({emp.employee_id})",
                    'subtitle': f"Phone: {emp.phone_number or 'N/A'}",
                    'url': f"/employees/{emp.id}/",
                    'icon': 'bi-person'
                })
            for ast in assets:
                results.append({
                    'type': 'Asset',
                    'title': f"{ast.asset_name} ({ast.asset_code})",
                    'subtitle': f"Status: {ast.current_status} | SN: {ast.serial_number or 'N/A'}",
                    'url': f"/assets/{ast.id}/",
                    'icon': 'bi-box-seam'
                })

            return JsonResponse({'query': query, 'results': results})

        context = {
            'query': query,
            'employees': employees,
            'assets': assets,
        }
        return render(request, 'core/search_results.html', context)
