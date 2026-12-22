from django.db import migrations

# Corrections from the owner (22 Dec 2026). Each update only touches a row that still
# holds the value the earlier migrations gave it.


def forwards(apps, schema_editor):
    Certification = apps.get_model('core', 'Certification')

    Certification.objects.filter(title='CIT', issuer='').update(
        title='Certificate in Information Technology (CIT)',
        issuer='Memon Industrial & Technical Institute (MITI)',
        detail='6-month vocational certificate course, in collaboration with CDGK.',
        highlight='Grade A+',
        status='',
    )

    Certification.objects.filter(
        title__in=['UI/UX Design with Figma', 'Graphic Designing'], highlight='3-month course',
    ).update(highlight='')

    Certification.objects.filter(title='AI & Data Science', issuer='Professional IT Institute').update(
        issuer='Saylani Mass IT Training Program (SMIT)',
        detail='12-month program.',
    )


class Migration(migrations.Migration):
    dependencies = [('core', '0007_update_certificates_and_achievements')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
