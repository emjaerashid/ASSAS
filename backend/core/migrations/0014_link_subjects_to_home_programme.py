import re

from django.db import migrations

SUBJECT_PREFIX = re.compile(r'^[A-Za-z]+')


def link_home_programmes(apps, schema_editor):
    """Add each subject to the programme its code prefix names (BIT1013 -> BIT)."""
    Programme = apps.get_model('core', 'Programme')
    Subject = apps.get_model('core', 'Subject')
    programmes = {p.programme_code.upper(): p for p in Programme.objects.all()}
    for subject in Subject.objects.all():
        match = SUBJECT_PREFIX.match(subject.subject_code)
        home = programmes.get(match.group(0).upper()) if match else None
        if home is not None:
            subject.programmes.add(home)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0013_student_subjects'),
    ]

    operations = [
        migrations.RunPython(link_home_programmes, migrations.RunPython.noop),
    ]
