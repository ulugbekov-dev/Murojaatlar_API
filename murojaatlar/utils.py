import os

from django.http import FileResponse
from drf_spectacular.types import OpenApiTypes
from rest_framework.exceptions import NotFound

FAYL_SXEMA = {(200, "application/octet-stream"): OpenApiTypes.BINARY}


def fayl_javobi(fayl):
    if not fayl or not fayl.storage.exists(fayl.name):
        raise NotFound("Fayl topilmadi.")
    return FileResponse(fayl.open("rb"), as_attachment=True, filename=os.path.basename(fayl.name))
