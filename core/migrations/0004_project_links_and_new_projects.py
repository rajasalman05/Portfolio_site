from django.db import migrations
from django.db.models import F

# Live links for the portfolio projects, plus the projects added later.
# Idempotent: rows are matched by slug, existing rows only get their links filled in.

OLD_RSN_PORTFOLIO_DESC = (
    "My personal portfolio: a Django site with animations, a project showcase, a contact form that "
    "emails me, a downloadable CV and a built-in chatbot that answers questions about my work."
)

# (slug, fields used when the row has to be created)
NEW_PROJECTS = [
    {
        'slug': 'karobar-ai',
        'title': 'Karobar AI',
        'short_description': "AI assistant for shopkeepers, first built for the Build in Karachi competition.",
        'description': (
            "An AI assistant that turns a shopkeeper's manual bookkeeping into digital records from Roman Urdu "
            "or English input. It tracks daily and monthly sales, loans and low-stock items, and produces daily "
            "reports. First built for the Build in Karachi competition and now being improved for data safety, "
            "Roman Urdu understanding and UI/UX design."
        ),
        'tech_stack': 'AI Integration, Data Reports, Roman Urdu NLP',
        'github_url': 'https://github.com/rajasalman05/karobar-AI',
        'live_url': '',
    },
    {
        'slug': 'rsn-id-studio',
        'title': 'RSN ID Studio',
        'short_description': "Bulk school ID card maker built for my own ID card business.",
        'description': (
            "A tool for my school ID card business. It takes a school's card design and the student data and "
            "photos, adds QR codes, and produces class-wise PDFs ready for printing, along with approval "
            "sheets and bills. Used for schools from Montessori to Class 10."
        ),
        'tech_stack': 'Card Templates, Bulk PDF Output, Render',
        'github_url': '',
        'live_url': 'https://rsn-id-studio.onrender.com',
    },
    {
        'slug': 'egc-portal',
        'title': 'EGC Portal',
        'short_description': "Attendance, fees, homework, tests and results portal for a coaching center.",
        'description': (
            "A portal built for Educational Guidance Center (EGC), a coaching center. It handles daily "
            "attendance with a PDF report, student admissions and digital ID cards, fees, homework, tests and "
            "results for the owners, with portals for students, parents and teachers. Installable as a PWA."
        ),
        'tech_stack': 'Flask, PWA, PostgreSQL, Render',
        'github_url': '',
        'live_url': 'https://www.egcportal.site/',
    },
    {
        'slug': 'hr-management-system',
        'title': 'HR Management System',
        'short_description': "Cloud HR, attendance and payroll system (HCM Employee 360).",
        'description': (
            "A cloud-based human resource system, HCM Employee 360, for managing employees, attendance and "
            "payroll. Companies can register, sign in and keep their data in sync across devices."
        ),
        'tech_stack': 'HR, Attendance, Payroll, Render',
        'github_url': '',
        'live_url': 'https://hr-management-system-0gma.onrender.com',
    },
    {
        'slug': 'ayan-portfolio',
        'title': 'Ayan Portfolio',
        'short_description': "Portfolio website for Ayan.",
        'description': "A personal portfolio website designed and built for Ayan, deployed on its own domain.",
        'tech_stack': 'Web Design, Portfolio',
        'github_url': '',
        'live_url': 'https://www.ayanportfolio.site/',
    },
    {
        'slug': 'rsn-portfolio',
        'title': 'RSN Portfolio',
        'short_description': "My personal portfolio website, with 3D animations and a built-in chatbot.",
        'description': (
            "My personal portfolio: a React site with 3D-style animations, a project showcase, a contact "
            "form that emails me, a downloadable CV and a built-in chatbot that answers questions about my work."
        ),
        'tech_stack': 'React, Tailwind CSS, Animations',
        'github_url': '',
        'live_url': 'https://rajasalmannadeem.site/',
    },
]

# Links that are always set on an existing row (you gave these explicitly).
FORCE_LIVE = {
    'rsn-portfolio': 'https://rajasalmannadeem.site/',
}
# Existing row whose live link is only replaced when it still holds the old default.
EGC_SLUG = 'egc-coaching-center-platform'
EGC_OLD_LIVE = ('', 'https://egc-website.onrender.com')
EGC_LIVE = 'https://egccenter.site/'


def add_links(apps, schema_editor):
    Project = apps.get_model('core', 'Project')

    missing = [p for p in NEW_PROJECTS if not Project.objects.filter(slug=p['slug']).exists()]
    if missing:
        # New projects go first: push the existing ones down, then add the new ones at 0..n-1.
        Project.objects.update(order=F('order') + len(missing))
        for i, p in enumerate(missing):
            Project.objects.create(
                slug=p['slug'], title=p['title'],
                short_description=p['short_description'], description=p['description'],
                tech_stack=p['tech_stack'], github_url=p['github_url'], live_url=p['live_url'],
                featured=True, order=i,
            )

    # Existing rows (created earlier by migration 0003 or in /admin/): fill in links.
    for p in NEW_PROJECTS:
        row = Project.objects.filter(slug=p['slug']).first()
        if row is None:
            continue
        changed = False
        forced = FORCE_LIVE.get(p['slug'])
        if forced and row.live_url != forced:
            row.live_url = forced
            changed = True
        elif not row.live_url and p['live_url']:
            row.live_url = p['live_url']
            changed = True
        if not row.github_url and p['github_url']:
            row.github_url = p['github_url']
            changed = True
        if p['slug'] == 'rsn-portfolio' and row.description == OLD_RSN_PORTFOLIO_DESC:
            row.short_description = p['short_description']
            row.description = p['description']
            row.tech_stack = p['tech_stack']
            changed = True
        if changed:
            row.save()

    egc = Project.objects.filter(slug=EGC_SLUG).first()
    if egc is not None and egc.live_url in EGC_OLD_LIVE:
        egc.live_url = EGC_LIVE
        egc.save()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_add_latest_projects_and_certifications'),
    ]

    operations = [
        migrations.RunPython(add_links, migrations.RunPython.noop),
    ]
