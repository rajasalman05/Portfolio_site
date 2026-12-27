from django.db import migrations

# Owner's request (27 Dec 2026): big projects on top, small ones at the bottom.
# Featured projects always show first, so the big ones are featured.
ORDER = [
    # slug, featured
    ('rahnuma-ai-education', True),
    ('waterlink-delivery-app', True),
    ('karobar-ai', True),
    ('raja-store-ecommerce', True),
    ('egc-coaching-center-platform', False),
    ('hr-management-system', False),
    ('rsn-id-studio', False),
    ('rsn-portfolio', False),
    ('ayan-portfolio', False),
]


def forwards(apps, schema_editor):
    Project = apps.get_model('core', 'Project')
    known = {slug for slug, _ in ORDER}
    for i, (slug, featured) in enumerate(ORDER):
        Project.objects.filter(slug=slug).update(order=i, featured=featured)
    # Anything added by hand keeps its place relative to each other, after the list above.
    for j, p in enumerate(Project.objects.exclude(slug__in=known).order_by('order', 'id')):
        Project.objects.filter(pk=p.pk).update(order=len(ORDER) + j)


class Migration(migrations.Migration):
    dependencies = [('core', '0009_add_rahnuma')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
