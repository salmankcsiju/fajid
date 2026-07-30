import io
from io import BytesIO
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from assets.models import Asset, AssetAssignment
from activity_logs.utils import log_activity
from PIL import Image, ImageDraw

def generate_qr_code_image(asset_code):
    """Generates a PNG QR code / tag byte stream for an asset code."""
    try:
        import qrcode
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=8,
            border=3,
        )
        qr.add_data(f"FAJID-ASSET:{asset_code}")
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
    except ImportError:
        img = Image.new('RGB', (200, 200), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([10, 10, 190, 190], outline=(30, 58, 138), width=4)
        draw.rectangle([30, 30, 170, 70], fill=(30, 58, 138))
        draw.rectangle([50, 90, 150, 150], fill=(150, 150, 150))
        draw.rectangle([70, 110, 130, 130], fill=(0, 0, 0))

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"qr_{asset_code}.png")

@transaction.atomic
def assign_asset(asset, employee, assigned_by, expected_return_date=None, condition_at_assignment='Good', assignment_notes="", request=None):
    """Assigns an available asset to an employee atomically."""
    if asset.is_deleted:
        raise ValidationError("Cannot assign a deleted asset.")
    if asset.current_status != 'Available':
        raise ValidationError(f"Asset '{asset.asset_name}' is currently '{asset.current_status}'. Only 'Available' assets can be assigned.")

    if employee.is_deleted:
        raise ValidationError(f"Cannot assign asset to deleted employee '{employee.full_name}'.")


    asset.current_status = 'Assigned'
    asset.updated_by = assigned_by if (assigned_by and assigned_by.is_authenticated) else None
    asset.save()

    assignment = AssetAssignment.objects.create(
        asset=asset,
        employee=employee,
        assigned_date=timezone.now(),
        expected_return_date=expected_return_date,
        assignment_status='Active',
        condition_at_assignment=condition_at_assignment or asset.condition,
        assignment_notes=assignment_notes,
        assigned_by=assigned_by if (assigned_by and assigned_by.is_authenticated) else None
    )

    log_activity(
        user=assigned_by,
        action_type='ASSIGN',
        object_type='Asset',
        object_id=asset.id,
        object_repr=str(asset),
        description=f"Assigned asset '{asset.asset_name}' to {employee.full_name}.",
        request=request
    )

    return assignment

@transaction.atomic
def return_asset(assignment, returned_by, returned_date=None, condition_at_return='Good', return_notes="", next_status='Available', request=None):
    """Returns an assigned asset safely inside an atomic transaction."""
    asset = assignment.asset
    if assignment.assignment_status != 'Active':
        raise ValidationError("This assignment is already closed or inactive.")

    assignment.assignment_status = 'Returned'
    assignment.returned_date = returned_date or timezone.now()
    assignment.condition_at_return = condition_at_return
    assignment.return_notes = return_notes
    assignment.returned_by = returned_by if (returned_by and returned_by.is_authenticated) else None
    assignment.save()

    asset.current_status = next_status
    asset.condition = condition_at_return
    asset.updated_by = returned_by if (returned_by and returned_by.is_authenticated) else None
    asset.save()

    log_activity(
        user=returned_by,
        action_type='RETURN',
        object_type='Asset',
        object_id=asset.id,
        object_repr=str(asset),
        description=f"Returned asset '{asset.asset_name}' from {assignment.employee.full_name}. New status: {next_status}.",
        request=request
    )

    return assignment

@transaction.atomic
def transfer_asset(asset, target_employee, transferred_by, condition_at_transfer='Good', transfer_notes="", expected_return_date=None, request=None):
    """Transfers an assigned asset from its current employee to a target employee atomically."""
    active_assignment = asset.active_assignment()
    if not active_assignment:
        raise ValidationError(f"Asset '{asset.asset_code}' does not have an active assignment to transfer.")

    if active_assignment.employee.id == target_employee.id:
        raise ValidationError(f"Asset is already assigned to {target_employee.full_name}.")

    if target_employee.is_deleted:
        raise ValidationError(f"Target employee '{target_employee.full_name}' is deleted.")


    previous_employee_name = active_assignment.employee.full_name
    active_assignment.assignment_status = 'Transferred'
    active_assignment.returned_date = timezone.now()
    active_assignment.condition_at_return = condition_at_transfer
    active_assignment.return_notes = f"Transferred to {target_employee.full_name}. Note: {transfer_notes}"
    active_assignment.returned_by = transferred_by if (transferred_by and transferred_by.is_authenticated) else None
    active_assignment.save()

    new_assignment = AssetAssignment.objects.create(
        asset=asset,
        employee=target_employee,
        assigned_date=timezone.now(),
        expected_return_date=expected_return_date,
        assignment_status='Active',
        condition_at_assignment=condition_at_transfer,
        assignment_notes=f"Transferred from {previous_employee_name}. Note: {transfer_notes}",
        assigned_by=transferred_by if (transferred_by and transferred_by.is_authenticated) else None
    )

    asset.current_status = 'Assigned'
    asset.condition = condition_at_transfer
    asset.updated_by = transferred_by if (transferred_by and transferred_by.is_authenticated) else None
    asset.save()

    log_activity(
        user=transferred_by,
        action_type='TRANSFER',
        object_type='Asset',
        object_id=asset.id,
        object_repr=str(asset),
        description=f"Transferred asset '{asset.asset_name}' from {previous_employee_name} to {target_employee.full_name}.",
        request=request
    )

    return new_assignment
