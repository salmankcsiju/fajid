from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from employees.models import Employee, Designation, Site

class EmployeesAppTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(username='admin', password='Password123!')
        self.client.login(username='admin', password='Password123!')
        self.des = Designation.objects.create(name='Engineer')
        self.site = Site.objects.create(name='HQ Site')

    def test_employee_creation_and_soft_delete(self):
        response = self.client.post(reverse('employees:add'), {
            'employee_id': 'EMP-2001',
            'full_name': 'Test Employee',
            'designation': self.des.id,
            'site': self.site.id,
            'phone_number': '+1 555-0199',
        })
        self.assertEqual(response.status_code, 302)
        emp = Employee.objects.get(full_name='Test Employee')
        self.assertEqual(emp.employee_id, 'EMP-2001')
        self.assertEqual(emp.designation, self.des)
        self.assertEqual(emp.site, self.site)

        # Test soft delete
        response_delete = self.client.post(reverse('employees:delete', kwargs={'pk': emp.pk}))
        self.assertEqual(response_delete.status_code, 302)
        emp.refresh_from_db()
        self.assertTrue(emp.is_deleted)
