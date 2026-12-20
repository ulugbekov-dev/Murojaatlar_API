import shutil
import tempfile
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import Bolim, Murojaat

URL = "/api/murojaatlar/"
MEDIA = tempfile.mkdtemp()


def hujjat(nomi="hujjat.pdf", matn=b"%PDF-1.4 sinov"):
    return SimpleUploadedFile(nomi, matn)


@override_settings(MEDIA_ROOT=MEDIA)
class AsosiyTest(APITestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        cache.clear()
        self.admin = User.objects.create_user("admin", password="Parol-2026", is_staff=True)
        self.ali = User.objects.create_user("ali", password="Parol-2026")
        self.vali = User.objects.create_user("vali", password="Parol-2026")
        self.bolim = Bolim.objects.create(nomi="Texnik yordam")

    def namuna(self, nomi="Birinchi", **maydonlar):
        return Murojaat.objects.create(
            **{"mavzu": nomi, "matn": "Matn", "foydalanuvchi": self.ali, "bolim": self.bolim}
            | maydonlar
        )


class UmumiyTest(AsosiyTest):
    def test_sahifalash(self):
        for i in range(11):
            self.namuna(f"Nomi {i}")
        self.client.force_authenticate(self.ali)
        javob = self.client.get(URL)
        self.assertEqual(javob.status_code, 200)
        self.assertEqual(len(javob.data["results"]), 10)
        self.assertIsNotNone(javob.data["next"])

    def test_qidiruv(self):
        self.namuna("Olma daraxti")
        self.namuna("Qizil gul")
        self.client.force_authenticate(self.ali)
        self.assertEqual(len(self.client.get(URL, {"search": "olma"}).data["results"]), 1)

    def test_tartiblash(self):
        self.namuna("Yulduz")
        self.namuna("Anor")
        self.client.force_authenticate(self.ali)
        osish = self.client.get(URL, {"ordering": "mavzu"}).data["results"]
        kamayish = self.client.get(URL, {"ordering": "-mavzu"}).data["results"]
        self.assertEqual([x["mavzu"] for x in osish], ["Anor", "Yulduz"])
        self.assertEqual([x["mavzu"] for x in kamayish], ["Yulduz", "Anor"])

    def test_mehmon_huquqlari(self):
        self.assertEqual(self.client.get(URL).status_code, 401)
        self.assertEqual(self.client.post(URL, {}).status_code, 401)

    def test_fayl_yuklash_va_kochirib_olish(self):
        self.client.force_authenticate(self.ali)

        def yuborish(fayl):
            data = {"mavzu": "Yangi", "matn": "Matn", "bolim": self.bolim.pk} | {"ilova": fayl}
            return self.client.post("/api/murojaatlar/", data, format="multipart")

        self.assertEqual(yuborish(SimpleUploadedFile("virus.exe", b"MZ")).status_code, 400)
        self.assertEqual(yuborish(hujjat("skript.html", b"<script></script>")).status_code, 400)
        with patch("murojaatlar.validators.ENG_KATTA_HAJM", 5):
            self.assertEqual(yuborish(hujjat()).status_code, 400)

        javob = yuborish(hujjat())
        self.assertEqual(javob.status_code, 201)
        fayl = self.client.get(f"/api/murojaatlar/{javob.data['id']}/yuklab-olish/")
        self.assertEqual(fayl.status_code, 200)
        self.assertIn("attachment", fayl["Content-Disposition"])
        fayl.close()

    def test_media_papka_yopiq(self):
        self.assertEqual(self.client.get("/media/fayl.pdf").status_code, 302)
        self.client.force_login(self.ali)
        self.assertEqual(self.client.get("/media/fayl.pdf").status_code, 302)

    def test_ssr_va_csr_sahifalar(self):
        self.namuna("Olma")
        self.assertEqual(self.client.get("/").status_code, 302)
        self.client.force_login(self.ali)
        self.assertContains(self.client.get("/"), "Olma")
        self.assertNotContains(self.client.get("/", {"q": "yoq"}), "<td>Olma</td>")
        csr = self.client.get("/csr/")
        self.assertContains(csr, "js/csr.js")
        self.assertNotContains(csr, "Olma")

    def test_hujjatlar_ochiladi(self):
        for manzil in ["/api/schema/", "/api/docs/", "/api/redoc/"]:
            self.assertEqual(self.client.get(manzil).status_code, 200)


class MurojaatlarTest(AsosiyTest):
    def test_birovning_murojaati_korinmaydi(self):
        murojaat = self.namuna()
        self.client.force_authenticate(self.vali)
        self.assertEqual(self.client.get(f"{URL}{murojaat.pk}/").status_code, 404)
        data = {"murojaat": murojaat.pk, "matn": "x"}
        self.assertEqual(self.client.post("/api/xabarlar/", data).status_code, 400)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get(f"{URL}{murojaat.pk}/").status_code, 200)

    def test_holatni_admin_ozgartiradi(self):
        manzil = f"{URL}{self.namuna().pk}/holat/"
        self.client.force_authenticate(self.ali)
        self.assertEqual(self.client.post(manzil, {"holat": "yopilgan"}).status_code, 403)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.post(manzil, {"holat": "xato"}).status_code, 400)
        self.assertEqual(self.client.post(manzil, {}).status_code, 400)
        self.assertEqual(self.client.post(manzil, {"holat": "yopilgan"}).data["holat"], "yopilgan")

    def test_yozishma(self):
        murojaat = self.namuna()
        data = {"murojaat": murojaat.pk, "matn": "Salom"}
        self.client.force_authenticate(self.ali)
        self.assertEqual(self.client.post("/api/xabarlar/", data).status_code, 201)
        murojaat.refresh_from_db()
        self.assertEqual(murojaat.holat, "yangi")
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.post("/api/xabarlar/", data).status_code, 201)
        murojaat.refresh_from_db()
        self.assertEqual(murojaat.holat, "jarayonda")

        murojaat.holat = "yopilgan"
        murojaat.save()
        self.client.force_authenticate(self.ali)
        self.assertEqual(self.client.post("/api/xabarlar/", data).status_code, 400)
        javob = self.client.get("/api/xabarlar/", {"murojaat": murojaat.pk})
        self.assertEqual(len(javob.data["results"]), 2)

    def test_holat_filtri(self):
        self.namuna("Yangi")
        self.namuna("Yopiq", holat="yopilgan")
        self.client.force_authenticate(self.ali)
        javob = self.client.get(URL, {"holat": "yopilgan"}).data["results"]
        self.assertEqual([m["mavzu"] for m in javob], ["Yopiq"])
