from django.db import IntegrityError
from django.db.models import ProtectedError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler, set_rollback


def xato_javobi(exc, context):
    if isinstance(exc, ProtectedError):
        xabar = "Bu yozuvga boshqa ma'lumotlar bog'langan, uni o'chirib bo'lmaydi."
    elif isinstance(exc, IntegrityError):
        xabar = "Bunday yozuv allaqachon mavjud."
    else:
        return exception_handler(exc, context)

    set_rollback()
    return Response({"detail": xabar}, status=status.HTTP_409_CONFLICT)
