from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import ApplicationVersion
from assets.models import AssetCategory
from employees.models import Designation, Site

class Command(BaseCommand):
    help = 'Seeds database with standard default categories, designations, sites, and application version.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Initializing Fajid master setup..."))

        # 1. Application Version
        app_ver, created = ApplicationVersion.objects.get_or_create(
            version='1.0.0',
            defaults={
                'release_name': 'Operational Release',
                'release_notes': 'Fajid PWA Employee Asset & Item Management System.',
                'is_current': True,
                'released_at': timezone.now(),
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Initialized ApplicationVersion 1.0.0"))

        # 2. Default Designations
        designations = ['Senior Engineer', 'Software Developer', 'Project Manager', 'System Administrator', 'HR Officer', 'Technician', 'Supervisor']
        for des_name in designations:
            Designation.objects.get_or_create(name=des_name, defaults={'is_active': True})
        self.stdout.write(self.style.SUCCESS("Seeded default designations."))

        # 3. Default Workplace Sites
        sites = [('Main HQ Office', 'Headquarters Building'), ('Project Site Alpha', 'Primary Operational Site'), ('Factory Site B', 'Industrial Facility')]
        for s_name, addr in sites:
            Site.objects.get_or_create(name=s_name, defaults={'location_address': addr, 'is_active': True})
        self.stdout.write(self.style.SUCCESS("Seeded default workplace sites."))

        # 4. Default Asset Categories
        categories_data = [
            ('Laptop', 'LAP', 'Laptop computers', 'bi-laptop'),
            ('Mobile Phone', 'MOB', 'Smartphones & mobile devices', 'bi-phone'),
            ('SIM Card', 'SIM', 'Corporate SIM cards', 'bi-sim-card'),
            ('ID Card', 'IDC', 'Access control ID cards', 'bi-card-heading'),
            ('Monitor', 'MON', 'Desktop monitors', 'bi-display'),
            ('Keyboard', 'KEY', 'Keyboards', 'bi-keyboard'),
            ('Mouse', 'MOU', 'Mice & pointers', 'bi-mouse'),
            ('Uniform', 'UNI', 'Uniforms & safety gear', 'bi-person-badge'),
            ('Tool', 'TOL', 'Hardware tools', 'bi-tools'),
            ('Key', 'KY', 'Office & room keys', 'bi-key'),
            ('Document', 'DOC', 'Company documents', 'bi-file-earmark-text'),
            ('Other', 'OTH', 'Other miscellaneous items', 'bi-box-seam'),
        ]

        for name, code, desc, icon in categories_data:
            AssetCategory.objects.get_or_create(
                code=code,
                defaults={'name': name, 'description': desc, 'icon': icon, 'is_active': True}
            )

        self.stdout.write(self.style.SUCCESS("Seeded default asset categories."))
        self.stdout.write(self.style.SUCCESS("Initialization completed successfully."))
