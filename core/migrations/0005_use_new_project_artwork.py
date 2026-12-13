from django.db import migrations

# WaterLink, Raja Store and Sparkle & Shine had uploaded pictures that looked unprofessional.
# Clearing the uploaded image makes the site show the new artwork in static/images/projects/.
# The old files stay in Cloudinary, and uploading a picture in /admin/ later takes priority again.
SLUGS = [
    'waterlink-water-supply-app', 'waterlink-delivery-app',
    'raja-store', 'raja-store-ecommerce',
    'sparkle-shine',
]


def clear_old_images(apps, schema_editor):
    Project = apps.get_model('core', 'Project')
    Project.objects.filter(slug__in=SLUGS).update(image='')


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0004_project_links_and_new_projects'),
    ]

    operations = [
        migrations.RunPython(clear_old_images, migrations.RunPython.noop),
    ]
