from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models

from .validators import hajm_tekshir


class Bolim(models.Model):
    nomi = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["nomi"]
        verbose_name_plural = "bo'limlar"

    def __str__(self):
        return self.nomi


class Murojaat(models.Model):
    class Holat(models.TextChoices):
        YANGI = "yangi", "Yangi"
        JARAYONDA = "jarayonda", "Jarayonda"
        YOPILGAN = "yopilgan", "Yopilgan"

    foydalanuvchi = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="murojaatlar"
    )
    bolim = models.ForeignKey(Bolim, on_delete=models.PROTECT, related_name="murojaatlar")
    mavzu = models.CharField(max_length=150)
    matn = models.TextField()
    ilova = models.FileField(
        upload_to="murojaatlar/",
        blank=True,
        validators=[
            FileExtensionValidator(["pdf", "docx", "xlsx", "txt", "png", "jpg"]),
            hajm_tekshir,
        ],
    )
    holat = models.CharField(max_length=10, choices=Holat.choices, default=Holat.YANGI)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        verbose_name_plural = "murojaatlar"

    def __str__(self):
        return self.mavzu


class Xabar(models.Model):
    murojaat = models.ForeignKey(Murojaat, on_delete=models.CASCADE, related_name="xabarlar")
    muallif = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="xabarlar"
    )
    matn = models.TextField(max_length=2000)
    yuborilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        verbose_name_plural = "xabarlar"

    def __str__(self):
        return self.matn[:40]
