from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from murojaatlar.models import Bolim, Murojaat, Xabar


class Command(BaseCommand):
    help = "Sinab ko'rish uchun namunaviy ma'lumot qo'shadi"

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Bu buyruq faqat o'quv muhitida ishlaydi.")
        if User.objects.filter(username="demo").exists():
            self.stdout.write("Namunaviy ma'lumot avval qo'shilgan.")
            return

        demo = User.objects.create_user("demo", password="Demo-parol-2026")
        texnik = Bolim.objects.create(nomi="Texnik yordam")
        oquv = Bolim.objects.create(nomi="O'quv bo'limi")
        murojaat = Murojaat.objects.create(
            foydalanuvchi=demo,
            bolim=texnik,
            mavzu="Parolni tiklash",
            matn="Tizimga kira olmayapman.",
        )
        Murojaat.objects.create(
            foydalanuvchi=demo,
            bolim=oquv,
            mavzu="Ma'lumotnoma",
            matn="O'qish joyidan ma'lumotnoma kerak.",
        )
        Xabar.objects.create(murojaat=murojaat, muallif=demo, matn="Elektron pochtam o'zgargan.")
        self.stdout.write("Tayyor. Login: demo, parol: Demo-parol-2026")
