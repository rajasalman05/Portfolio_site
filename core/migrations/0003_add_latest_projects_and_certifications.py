from django.db import migrations
from django.db.models import F

# Added from the latest CV. Idempotent: rows are matched by slug / title, and anything
# already present (or edited in /admin/) is left alone.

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
    },
    {
        'slug': 'rsn-id-studio',
        'title': 'RSN ID Studio',
        'short_description': "School ID card generator built for my own ID card business.",
        'description': (
            "A tool for my school ID card business. It takes a school's card template and the student data "
            "files and turns them into class-wise PDFs ready for printing, in bulk. Used for schools from "
            "Montessori to Class 10."
        ),
        'tech_stack': 'Card Templates, Bulk PDF Output, Render',
    },
    {
        'slug': 'mywora',
        'title': 'MyWora',
        'short_description': "Workshop management platform with an admin panel and customer vehicle portals.",
        'description': (
            "A platform where workshop owners register their business and get an admin panel. It includes a "
            "ready-made website (or their own) and automatic vehicle portals for their customers."
        ),
        'tech_stack': 'Web Platform, Admin Panel, Customer Portals',
    },
    {
        'slug': 'rsn-portfolio',
        'title': 'RSN Portfolio',
        'short_description': "This portfolio website, with animations and a built-in chatbot.",
        'description': (
            "My personal portfolio: a Django site with animations, a project showcase, a contact form that "
            "emails me, a downloadable CV and a built-in chatbot that answers questions about my work."
        ),
        'tech_stack': 'Django, React, Chatbot',
        'live_url': 'https://rsnportfolio.site',
    },
]

CERTIFICATIONS = [
    ('AI & Data Science', 'Professional IT Institute', '1-year program', 'In progress'),
    ('UI/UX Design', '', 'Design certification', ''),
    ('Graphic Design', '', 'Design certification', ''),
    ('DIT', '', 'Diploma in Information Technology', ''),
    ('CIT', '', 'Certificate in Information Technology', ''),
    ('SuperComp26', 'Bahria University', 'AI hackathon, 30 Nov 2026', '2026'),
]


def add_content(apps, schema_editor):
    Project = apps.get_model('core', 'Project')
    Certification = apps.get_model('core', 'Certification')

    missing = [p for p in NEW_PROJECTS if not Project.objects.filter(slug=p['slug']).exists()]
    if missing:
        # Put the new projects first: push the existing ones down, then add the new ones at 0..n-1.
        Project.objects.update(order=F('order') + len(missing))
        for i, p in enumerate(missing):
            Project.objects.create(
                slug=p['slug'],
                title=p['title'],
                short_description=p['short_description'],
                description=p['description'],
                tech_stack=p['tech_stack'],
                live_url=p.get('live_url', ''),
                github_url=p.get('github_url', ''),
                featured=True,
                order=i,
            )

    for i, (title, issuer, detail, status) in enumerate(CERTIFICATIONS):
        if not Certification.objects.filter(title=title).exists():
            Certification.objects.create(title=title, issuer=issuer, detail=detail, status=status, order=i)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_certification'),
    ]

    operations = [
        migrations.RunPython(add_content, migrations.RunPython.noop),
    ]
