from django.core.management.base import BaseCommand

from core.images import shrink_photo
from core.models import Student


class Command(BaseCommand):
    help = 'Shrink student photos uploaded before automatic resizing. Safe to re-run.'

    def handle(self, *args, **options):
        shrunk_count = 0
        saved_bytes = 0
        for student in Student.objects.exclude(photo='').exclude(photo__isnull=True):
            photo = student.photo
            storage = photo.storage
            old_name = photo.name
            if not storage.exists(old_name):
                self.stdout.write(self.style.WARNING(f'  {student.user.student_id}: {old_name} is missing, skipped'))
                continue
            old_size = photo.size
            with storage.open(old_name, 'rb') as f:
                shrunk = shrink_photo(f)
            if shrunk is None or shrunk.size >= old_size:
                continue
            photo.save(shrunk.name, shrunk, save=False)
            Student.objects.filter(pk=student.pk).update(photo=photo.name)
            # Drop the original unless another student still points at it.
            if not Student.objects.filter(photo=old_name).exists():
                storage.delete(old_name)
            shrunk_count += 1
            saved_bytes += old_size - shrunk.size
            self.stdout.write(f'  {student.user.student_id}: {old_size // 1024} KB -> {shrunk.size // 1024} KB')
        self.stdout.write(self.style.SUCCESS(
            f'Shrunk {shrunk_count} photo(s), saving {saved_bytes // 1024} KB.'
        ))
