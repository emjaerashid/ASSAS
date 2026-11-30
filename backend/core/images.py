"""Shrinks uploaded student photos so they load quickly.

Photos are shown as small avatars (and at most ~120px in the detail popup),
but phone uploads are often 1MB+. They're re-encoded as JPEGs no larger than
PHOTO_MAX_SIZE on each side, which keeps them sharp at 2-3x pixel density
while cutting them to tens of kilobytes.
"""
from io import BytesIO
from pathlib import PurePosixPath

from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError

PHOTO_MAX_SIZE = 400
PHOTO_QUALITY = 85


def shrink_photo(file):
    """Returns a ContentFile with a shrunk JPEG version of an image file, or
    None when it's already small JPEG or isn't an image Pillow can read (it's
    then kept as uploaded rather than rejected)."""
    try:
        file.seek(0)
        with Image.open(file) as img:
            already_small = (
                img.format == 'JPEG' and max(img.size) <= PHOTO_MAX_SIZE
            )
            if already_small:
                return None
            img = ImageOps.exif_transpose(img)  # phone photos store rotation in EXIF
            img.thumbnail((PHOTO_MAX_SIZE, PHOTO_MAX_SIZE), Image.LANCZOS)
            if img.mode != 'RGB':
                # Flatten transparency onto white rather than black.
                background = Image.new('RGB', img.size, 'white')
                rgba = img.convert('RGBA')
                background.paste(rgba, mask=rgba.getchannel('A'))
                img = background
            out = BytesIO()
            img.save(out, 'JPEG', quality=PHOTO_QUALITY, optimize=True, progressive=True)
    except (UnidentifiedImageError, OSError, ValueError):
        return None
    finally:
        file.seek(0)

    name = PurePosixPath(file.name or 'photo').stem + '.jpg'
    return ContentFile(out.getvalue(), name=name)
