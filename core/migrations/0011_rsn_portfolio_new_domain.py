from django.db import migrations

# 27 Dec 2026: this Django site moved to rajasalmannadeem.site
# (rsnportfolio.site now serves the static portfolio).


def forwards(apps, schema_editor):
    Project = apps.get_model('core', 'Project')
    Project.objects.filter(slug='rsn-portfolio', live_url__in=[
        'https://rsnportfolio.site', 'https://rsnportfolio.site/', 'https://www.rsnportfolio.site',
    ]).update(live_url='https://www.rajasalmannadeem.site')


class Migration(migrations.Migration):
    dependencies = [('core', '0010_order_projects_by_size')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
