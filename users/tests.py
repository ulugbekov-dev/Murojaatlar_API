from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.test import APIClient, APITestCase

PAROL = "Kuchli-Parol-2026"


class AuthTest(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("ali", "ali@example.com", PAROL)
        self.kirish = {"username": "ali", "password": PAROL}

    def test_royxatdan_otish(self):
        javob = self.client.post("/api/auth/register/", {"username": "vali", "password": PAROL})
        self.assertEqual(javob.status_code, 201)
        self.assertNotIn("password", javob.data)
        self.assertTrue(User.objects.get(username="vali").check_password(PAROL))

    def test_oddiy_parol_qabul_qilinmaydi(self):
        javob = self.client.post(
            "/api/auth/register/", {"username": "vali", "password": "12345678"}
        )
        self.assertEqual(javob.status_code, 400)
        self.assertIn("password", javob.data)

    def test_token_orqali_kirish_va_chiqish(self):
        token = self.client.post("/api/auth/token/", self.kirish).data["token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.get("/api/auth/me/").data["username"], "ali")
        self.assertEqual(self.client.post("/api/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_jwt_orqali_kirish(self):
        tokenlar = self.client.post("/api/auth/jwt/", self.kirish).data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokenlar['access']}")
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)

        javob = self.client.post("/api/auth/jwt/refresh/", {"refresh": tokenlar["refresh"]})
        self.assertIn("access", javob.data)

    def test_session_csrf_bilan_himoyalangan(self):
        client = APIClient(enforce_csrf_checks=True)
        client.login(**self.kirish)
        self.assertEqual(client.get("/api/auth/me/").status_code, 200)
        self.assertEqual(client.patch("/api/auth/me/", {"first_name": "Ali"}).status_code, 403)

    def test_profil_mehmonga_yopiq(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_admin_huquqini_ozi_ola_olmaydi(self):
        self.client.force_authenticate(self.user)
        self.client.patch("/api/auth/me/", {"is_staff": True, "first_name": "Ali"})
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_staff)
        self.assertEqual(self.user.first_name, "Ali")

    def test_kop_urinish_cheklanadi(self):
        xato = {"username": "ali", "password": "xato"}
        kodlar = [self.client.post("/api/auth/token/", xato).status_code for _ in range(11)]
        self.assertEqual(kodlar[0], 400)
        self.assertEqual(kodlar[-1], 429)
