from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from accounts.mixins import AdminRequiredMixin
from assets.models import Asset, AssetCategory, AssetAssignment
from assets.forms import (
    AssetForm, AssetAssignForm, AssetReturnForm, AssetTransferForm, AssetCategoryForm
)
from assets.services import (
    assign_asset, return_asset, transfer_asset, generate_qr_code_image
)
from activity_logs.utils import log_activity

class AssetListView(AdminRequiredMixin, View):
    template_name = 'assets/list.html'

    def get(self, request):
        queryset = Asset.objects.filter(is_deleted=False).select_related('category').prefetch_related('assignments')

        query = request.GET.get('q', '').strip()
        category_id = request.GET.get('category', '').strip()
        status = request.GET.get('status', '').strip()
        condition = request.GET.get('condition', '').strip()

        if query:
            queryset = queryset.filter(
                Q(asset_code__icontains=query) |
                Q(asset_name__icontains=query) |
                Q(brand_name__icontains=query) |
                Q(model_name__icontains=query) |
                Q(serial_number__icontains=query) |
                Q(barcode__icontains=query) |
                Q(vendor__icontains=query)
            )

        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if status:
            queryset = queryset.filter(current_status=status)
        if condition:
            queryset = queryset.filter(condition=condition)

        paginator = Paginator(queryset, 15)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        categories = AssetCategory.objects.filter(is_active=True)

        context = {
            'page_obj': page_obj,
            'query': query,
            'category_id': category_id,
            'status': status,
            'condition': condition,
            'categories': categories,
            'status_choices': Asset.STATUS_CHOICES,
            'condition_choices': Asset.CONDITION_CHOICES,
        }
        return render(request, self.template_name, context)

class AssetDetailView(AdminRequiredMixin, View):
    template_name = 'assets/detail.html'

    def get(self, request, pk):
        asset = get_object_or_404(Asset.objects.select_related('category'), pk=pk, is_deleted=False)
        assignments = asset.assignments.select_related('employee', 'assigned_by', 'returned_by').all()
        current_assignment = asset.active_assignment()

        context = {
            'asset': asset,
            'assignments': assignments,
            'current_assignment': current_assignment,
        }
        return render(request, self.template_name, context)

class AssetCreateView(AdminRequiredMixin, View):
    template_name = 'assets/form.html'

    def get(self, request):
        form = AssetForm()
        return render(request, self.template_name, {'form': form, 'title': 'Add New Asset'})

    def post(self, request):
        form = AssetForm(request.POST, request.FILES)
        if form.is_valid():
            asset = form.save(commit=False)
            asset.created_by = request.user
            asset.updated_by = request.user

            if asset.asset_code:
                qr_file = generate_qr_code_image(asset.asset_code)
                asset.qr_code.save(qr_file.name, qr_file, save=False)

            asset.save()

            log_activity(
                user=request.user,
                action_type='CREATE',
                object_type='Asset',
                object_id=asset.id,
                object_repr=str(asset),
                description=f"Added new asset '{asset.asset_name}' ({asset.asset_code}).",
                request=request
            )

            messages.success(request, f"Asset '{asset.asset_name}' added successfully!")
            return redirect('assets:detail', pk=asset.pk)

        return render(request, self.template_name, {'form': form, 'title': 'Add New Asset'})

class AssetUpdateView(AdminRequiredMixin, View):
    template_name = 'assets/form.html'

    def get(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        form = AssetForm(instance=asset)
        return render(request, self.template_name, {'form': form, 'title': f"Edit Asset: {asset.asset_name}", 'asset': asset})

    def post(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        form = AssetForm(request.POST, request.FILES, instance=asset)

        if form.is_valid():
            updated_asset = form.save(commit=False)
            updated_asset.updated_by = request.user

            if not updated_asset.qr_code:
                qr_file = generate_qr_code_image(updated_asset.asset_code)
                updated_asset.qr_code.save(qr_file.name, qr_file, save=False)

            updated_asset.save()

            log_activity(
                user=request.user,
                action_type='UPDATE',
                object_type='Asset',
                object_id=updated_asset.id,
                object_repr=str(updated_asset),
                description=f"Updated asset '{updated_asset.asset_name}'.",
                request=request
            )

            messages.success(request, f"Asset '{updated_asset.asset_name}' updated successfully!")
            return redirect('assets:detail', pk=updated_asset.pk)

        return render(request, self.template_name, {'form': form, 'title': f"Edit Asset: {asset.asset_name}", 'asset': asset})

class AssetDeleteView(AdminRequiredMixin, View):
    template_name = 'assets/confirm_delete.html'

    def get(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        return render(request, self.template_name, {'asset': asset})

    def post(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        if asset.current_status == 'Assigned':
            messages.error(request, f"Cannot delete asset '{asset.asset_name}' because it is currently assigned. Return the asset first.")
            return redirect('assets:detail', pk=asset.pk)

        asset.is_deleted = True
        asset.deleted_at = timezone.now()
        asset.deleted_by = request.user
        asset.save()

        log_activity(
            user=request.user,
            action_type='DELETE',
            object_type='Asset',
            object_id=asset.id,
            object_repr=str(asset),
            description=f"Soft deleted asset '{asset.asset_name}'.",
            request=request
        )

        messages.success(request, f"Asset '{asset.asset_name}' deleted successfully.")
        return redirect('assets:list')

class AssetAssignView(AdminRequiredMixin, View):
    template_name = 'assets/assign_form.html'

    def get(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        if asset.current_status != 'Available':
            messages.warning(request, f"Asset '{asset.asset_name}' is currently '{asset.current_status}' and cannot be assigned.")
            return redirect('assets:detail', pk=asset.pk)

        form = AssetAssignForm()
        return render(request, self.template_name, {'form': form, 'asset': asset})

    def post(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        form = AssetAssignForm(request.POST)

        if form.is_valid():
            try:
                assign_asset(
                    asset=asset,
                    employee=form.cleaned_data['employee'],
                    assigned_by=request.user,
                    expected_return_date=form.cleaned_data.get('expected_return_date'),
                    condition_at_assignment=form.cleaned_data.get('condition_at_assignment'),
                    assignment_notes=form.cleaned_data.get('assignment_notes'),
                    request=request
                )
                messages.success(request, f"Asset '{asset.asset_name}' assigned to {form.cleaned_data['employee'].full_name} successfully!")
                return redirect('assets:detail', pk=asset.pk)
            except Exception as e:
                messages.error(request, f"Assignment failed: {str(e)}")

        return render(request, self.template_name, {'form': form, 'asset': asset})

class AssetReturnView(AdminRequiredMixin, View):
    template_name = 'assets/return_form.html'

    def get(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        assignment = asset.active_assignment()
        if not assignment:
            messages.warning(request, f"Asset '{asset.asset_name}' does not have an active assignment to return.")
            return redirect('assets:detail', pk=asset.pk)

        form = AssetReturnForm(initial={'condition_at_return': asset.condition})
        return render(request, self.template_name, {'form': form, 'asset': asset, 'assignment': assignment})

    def post(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        assignment = asset.active_assignment()
        if not assignment:
            messages.error(request, "No active assignment found for this asset.")
            return redirect('assets:detail', pk=asset.pk)

        form = AssetReturnForm(request.POST)
        if form.is_valid():
            try:
                return_asset(
                    assignment=assignment,
                    returned_by=request.user,
                    returned_date=form.cleaned_data.get('returned_date'),
                    condition_at_return=form.cleaned_data.get('condition_at_return'),
                    return_notes=form.cleaned_data.get('return_notes'),
                    next_status=form.cleaned_data.get('next_status'),
                    request=request
                )
                messages.success(request, f"Asset '{asset.asset_name}' returned successfully.")
                return redirect('assets:detail', pk=asset.pk)
            except Exception as e:
                messages.error(request, f"Return operation failed: {str(e)}")

        return render(request, self.template_name, {'form': form, 'asset': asset, 'assignment': assignment})

class AssetTransferView(AdminRequiredMixin, View):
    template_name = 'assets/transfer_form.html'

    def get(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        assignment = asset.active_assignment()
        if not assignment:
            messages.warning(request, f"Asset '{asset.asset_name}' is not currently assigned to any employee.")
            return redirect('assets:detail', pk=asset.pk)

        form = AssetTransferForm(initial={'condition_at_transfer': asset.condition})
        return render(request, self.template_name, {'form': form, 'asset': asset, 'assignment': assignment})

    def post(self, request, pk):
        asset = get_object_or_404(Asset, pk=pk, is_deleted=False)
        assignment = asset.active_assignment()
        if not assignment:
            messages.error(request, "No active assignment found for transfer.")
            return redirect('assets:detail', pk=asset.pk)

        form = AssetTransferForm(request.POST)
        if form.is_valid():
            try:
                transfer_asset(
                    asset=asset,
                    target_employee=form.cleaned_data['target_employee'],
                    transferred_by=request.user,
                    condition_at_transfer=form.cleaned_data.get('condition_at_transfer'),
                    transfer_notes=form.cleaned_data.get('transfer_notes'),
                    expected_return_date=form.cleaned_data.get('expected_return_date'),
                    request=request
                )
                messages.success(request, f"Asset '{asset.asset_name}' transferred to {form.cleaned_data['target_employee'].full_name} successfully!")
                return redirect('assets:detail', pk=asset.pk)
            except Exception as e:
                messages.error(request, f"Transfer operation failed: {str(e)}")

        return render(request, self.template_name, {'form': form, 'asset': asset, 'assignment': assignment})

# Category Management Views
class CategoryListView(AdminRequiredMixin, View):
    template_name = 'master_data/categories_list.html'
    def get(self, request):
        categories = AssetCategory.objects.all()
        return render(request, self.template_name, {'categories': categories})

class CategoryCreateView(AdminRequiredMixin, View):
    template_name = 'master_data/category_form.html'
    def get(self, request):
        form = AssetCategoryForm()
        return render(request, self.template_name, {'form': form, 'title': 'Add Category'})
    def post(self, request):
        form = AssetCategoryForm(request.POST)
        if form.is_valid():
            cat = form.save()
            log_activity(user=request.user, action_type='CREATE', object_type='AssetCategory', object_id=cat.id, object_repr=str(cat), description=f"Created category '{cat.name}'.", request=request)
            messages.success(request, f"Category '{cat.name}' created.")
            return redirect('assets:categories_list')
        return render(request, self.template_name, {'form': form, 'title': 'Add Category'})

class CategoryUpdateView(AdminRequiredMixin, View):
    template_name = 'master_data/category_form.html'
    def get(self, request, pk):
        cat = get_object_or_404(AssetCategory, pk=pk)
        form = AssetCategoryForm(instance=cat)
        return render(request, self.template_name, {'form': form, 'title': f"Edit Category: {cat.name}"})
    def post(self, request, pk):
        cat = get_object_or_404(AssetCategory, pk=pk)
        form = AssetCategoryForm(request.POST, instance=cat)
        if form.is_valid():
            cat = form.save()
            log_activity(user=request.user, action_type='UPDATE', object_type='AssetCategory', object_id=cat.id, object_repr=str(cat), description=f"Updated category '{cat.name}'.", request=request)
            messages.success(request, f"Category '{cat.name}' updated.")
            return redirect('assets:categories_list')
        return render(request, self.template_name, {'form': form, 'title': f"Edit Category: {cat.name}"})
