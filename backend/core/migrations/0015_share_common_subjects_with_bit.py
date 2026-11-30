from django.db import migrations

# University-wide requirements BIT takes alongside BCSSE: English, the MPU
# compulsory subjects and co-curriculum. Mirrors COMMON_SUBJECTS in seed_data.
COMMON_SUBJECTS = [
    'BEN1013', 'BEN1023', 'BEN2013',
    'MPU3113', 'MPU3123', 'MPU3133', 'MPU3143', 'MPU3212',
    'BCS2072',
]


def share_with_bit(apps, schema_editor):
    Programme = apps.get_model('core', 'Programme')
    Subject = apps.get_model('core', 'Subject')
    bit = Programme.objects.filter(programme_code='BIT').first()
    if bit is None:
        return
    bit.subjects.add(*Subject.objects.filter(subject_code__in=COMMON_SUBJECTS))


def unshare_with_bit(apps, schema_editor):
    Programme = apps.get_model('core', 'Programme')
    Subject = apps.get_model('core', 'Subject')
    bit = Programme.objects.filter(programme_code='BIT').first()
    if bit is None:
        return
    bit.subjects.remove(*Subject.objects.filter(subject_code__in=COMMON_SUBJECTS))


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0014_link_subjects_to_home_programme'),
    ]

    operations = [
        migrations.RunPython(share_with_bit, unshare_with_bit),
    ]
