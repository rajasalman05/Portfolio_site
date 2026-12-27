from django.db import migrations
from django.db.models import F, Q


def add_rahnuma(apps, schema_editor):
    Project = apps.get_model('core', 'Project')
    if Project.objects.filter(Q(slug='rahnuma-ai-education') | Q(title__icontains='rahnuma')).exists():
        return
    Project.objects.update(order=F('order') + 1)
    Project.objects.create(
        slug='rahnuma-ai-education',
        title='Rahnuma — AI-Powered Education Platform',
        short_description="Every student's personal learning guide, with AI study notes and performance prediction.",
        description=(
            "Rahnuma is a smart school platform that works as a personal learning guide for every student. "
            "It predicts each student's performance, reads handwritten answers, writes AI study notes and "
            "uses a planning agent to build a study plan.\n\n"
            "Students see their marks, take quizzes and get a plan. Teachers track their class, set quizzes "
            "and spot at-risk students early."
        ),
        tech_stack='AI / Machine Learning, Supabase (PostgreSQL), Railway',
        live_url='https://rehnuma-ai-powered-education-system-production.up.railway.app',
        featured=True,
        order=0,
    )


class Migration(migrations.Migration):
    dependencies = [('core', '0008_certificate_corrections')]
    operations = [migrations.RunPython(add_rahnuma, migrations.RunPython.noop)]
