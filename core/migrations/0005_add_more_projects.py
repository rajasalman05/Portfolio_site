from django.db import migrations
from django.db.models import F, Q

# Idempotent: a project is skipped if a row with the same slug or title already exists,
# so anything you already added or edited is left alone.

NEW_PROJECTS = [
    {
        'slug': 'hr-management-system',
        'title': 'HCM Employee 360',
        'short_description': "HR, attendance and payroll system with an admin dashboard.",
        'description': (
            "A complete HR management system for small companies. Admins manage employee records and "
            "departments, track daily check-ins and late arrivals, approve leave requests and issue payslips. "
            "The admin dashboard shows today's attendance by department and check-ins for the last 7 days."
        ),
        'tech_stack': 'HTML, CSS, JavaScript, Charts, Render',
        'live_url': 'https://hr-management-system-0gma.onrender.com',
    },
    {
        'slug': 'waterlink-delivery-app',
        'title': 'WaterLink',
        'short_description': "On-demand water delivery app connecting customers with RO plant vendors.",
        'description': (
            "A mobile ordering platform connecting customers with RO plants, filter plants and water brands, "
            "designed across 40 Figma screens for vendor, customer and admin roles. Built with Flutter on the "
            "frontend and Django REST Framework on the backend, with JWT auth, Google Maps for finding "
            "suppliers and Firebase push notifications."
        ),
        'tech_stack': 'Flutter, Django REST Framework, Firebase, Google Maps API',
    },
    {
        'slug': 'raja-store-ecommerce',
        'title': 'Raja Store',
        'short_description': "Dark, premium-themed e-commerce platform for a general online store.",
        'description': (
            "A dark, premium-themed online store for a Pakistani retailer selling electronics, earbuds, "
            "fashion and gadgets. React frontend with a violet brand identity, backed by a Django REST API "
            "and PostgreSQL, with an admin dashboard, coupon system and WhatsApp-based order flow."
        ),
        'tech_stack': 'React, Django REST Framework, PostgreSQL',
    },
    {
        'slug': 'ayan-portfolio',
        'title': 'Ayan Portfolio',
        'short_description': "Personal portfolio website with dark and light themes.",
        'description': (
            "A personal portfolio website with a project showcase, dark and light theme toggle, smooth "
            "responsive layout and a floating WhatsApp contact button."
        ),
        'tech_stack': 'Python, HTML, CSS, JavaScript',
        'github_url': 'https://github.com/rajasalman05/ayan_portfolio',
    },
]


def add_projects(apps, schema_editor):
    Project = apps.get_model('core', 'Project')
    missing = [
        p for p in NEW_PROJECTS
        if not Project.objects.filter(Q(slug=p['slug']) | Q(title__iexact=p['title'])).exists()
    ]
    if not missing:
        return
    Project.objects.update(order=F('order') + len(missing))
    for i, p in enumerate(missing):
        Project.objects.create(
            slug=p['slug'], title=p['title'],
            short_description=p['short_description'], description=p['description'],
            tech_stack=p['tech_stack'], live_url=p.get('live_url', ''),
            github_url=p.get('github_url', ''), featured=False, order=i,
        )


class Migration(migrations.Migration):
    dependencies = [('core', '0004_pageview')]
    operations = [migrations.RunPython(add_projects, migrations.RunPython.noop)]
