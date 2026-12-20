from django.core.exceptions import ValidationError

ENG_KATTA_HAJM = 5 * 1024 * 1024


def hajm_tekshir(fayl):
    if fayl.size > ENG_KATTA_HAJM:
        raise ValidationError("Fayl hajmi 5 MB dan oshmasligi kerak.")
