from django.db import migrations

# Details taken from the certificates themselves. Rows the owner already edited in the
# dashboard are left alone: an existing row is only updated while its issuer is still empty
# (the way migration 0003 created it).

UPDATES = {
    # old title -> new values
    'DIT': dict(
        title='Diploma in Information Technology (DIT)',
        issuer='Memon Industrial & Technical Institute (MITI)',
        detail='12-month vocational diploma, in collaboration with CDGK.',
        period='Jul 2024 – Jun 2025', highlight='Grade A+', status='', order=1,
    ),
    'UI/UX Design': dict(
        title='UI/UX Design with Figma',
        issuer='Bano Qabil · Alkhidmat',
        detail='3-month certificate course, academic partner Sindh Board of Technical Education.',
        period='Nov 2025 – Feb 2026', highlight='3-month course', status='', order=2,
    ),
    'Graphic Design': dict(
        title='Graphic Designing',
        issuer='Bano Qabil · Alkhidmat',
        detail='3-month certificate course, academic partner Sindh Board of Technical Education.',
        period='Aug 2025 – Oct 2025', highlight='3-month course', status='', order=3,
    ),
}

SUPERCOMP = dict(
    kind='achievement', title='SuperComp26 — AI Hackathon', issuer='Bahria University',
    detail='Competed with a team of 3 in an AI hackathon hosted by Bahria University.',
    period='30 Nov 2026', highlight='AI hackathon', status='',
)

NEW_ACHIEVEMENTS = [
    dict(
        kind='achievement', title='Codeforce DSU 2026',
        issuer='DHA Suffa University · Department of Computer Science',
        detail='Certificate of Appreciation for taking part in the programming workshops and the Speed Programming Competition.',
        period='2026', highlight='Speed programming',
    ),
    dict(
        kind='achievement', title='Coding Night Hackathon',
        issuer='Saylani IT Training Programme (SMIT)',
        detail='Certificate of Participation for a 12-hour overnight coding hackathon by Saylani Welfare International Trust.',
        period='2026', highlight='12-hour hackathon',
    ),
]


def forwards(apps, schema_editor):
    Certification = apps.get_model('core', 'Certification')

    for old_title, values in UPDATES.items():
        row = Certification.objects.filter(title=old_title, issuer='').first()
        if row:
            for k, v in values.items():
                setattr(row, k, v)
            row.save()

    row = Certification.objects.filter(title='SuperComp26').first()
    if row and row.detail == 'AI hackathon, 30 Nov 2026':
        for k, v in SUPERCOMP.items():
            setattr(row, k, v)
        row.order = 0
        row.save()

    for i, values in enumerate(NEW_ACHIEVEMENTS, start=1):
        if not Certification.objects.filter(title=values['title']).exists():
            Certification.objects.create(order=i, **values)


class Migration(migrations.Migration):
    dependencies = [('core', '0006_certification_kind_period')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
