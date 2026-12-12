from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Certification',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=120)),
                ('issuer', models.CharField(blank=True, help_text='Institute or organiser, e.g. Professional IT Institute', max_length=150)),
                ('detail', models.CharField(blank=True, help_text='One short line, e.g. Diploma in Information Technology', max_length=200)),
                ('status', models.CharField(blank=True, help_text='e.g. In progress, 2026', max_length=40)),
                ('order', models.PositiveIntegerField(default=0)),
            ],
            options={
                'ordering': ['order', 'id'],
            },
        ),
    ]
