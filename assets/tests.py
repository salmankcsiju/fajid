from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from employees.models import Employee, Designation
from assets.models import AssetCategory, Asset, AssetAssignment
from assets.services import assign_asset, return_asset, transfer_asset

class AssetsAppTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(username='admin', password='Password123!')
        self.client.login(username='admin', password='Password123!')

        self.category = AssetCategory.objects.create(name='Laptop', code='LAP', icon='bi-laptop')
        self.des = Designation.objects.create(name='Developer')

        self.employee1 = Employee.objects.create(employee_id='EMP-01', full_name='Emp One', designation=self.des)
        self.employee2 = Employee.objects.create(employee_id='EMP-02', full_name='Emp Two', designation=self.des)

        self.asset = Asset.objects.create(
            asset_code='FAJ-LAP-99',
            asset_name='Test Laptop',
            category=self.category,
            current_status='Available'
        )

    def test_assign_asset_workflow(self):
        assignment = assign_asset(self.asset, self.employee1, assigned_by=self.admin)
        self.asset.refresh_from_db()
        self.assertEqual(self.asset.current_status, 'Assigned')
        self.assertEqual(assignment.assignment_status, 'Active')

        with self.assertRaises(ValidationError):
            assign_asset(self.asset, self.employee2, assigned_by=self.admin)

    def test_return_asset_workflow(self):
        assignment = assign_asset(self.asset, self.employee1, assigned_by=self.admin)
        return_asset(assignment, returned_by=self.admin, next_status='Available')
        
        self.asset.refresh_from_db()
        assignment.refresh_from_db()
        self.assertEqual(self.asset.current_status, 'Available')
        self.assertEqual(assignment.assignment_status, 'Returned')

    def test_transfer_asset_workflow(self):
        assign_asset(self.asset, self.employee1, assigned_by=self.admin)
        new_assignment = transfer_asset(self.asset, self.employee2, transferred_by=self.admin)

        self.asset.refresh_from_db()
        self.assertEqual(self.asset.current_status, 'Assigned')
        self.assertEqual(new_assignment.employee, self.employee2)
        self.assertEqual(new_assignment.assignment_status, 'Active')
