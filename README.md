# Murojaatlar API

Yordam xizmati: murojaat yuborish, yozishma va holatni kuzatish. Django REST Framework asosidagi o'quv loyihasi.

## Ishga tushirish

Python 3.10 yoki undan yangi versiya kerak.

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py demo
python manage.py createsuperuser
python manage.py runserver
```

Linux va macOS da ikkinchi qator: `source venv/bin/activate`.

`demo` buyrug'i namunaviy ma'lumot qo'shadi. Login: `demo`, parol: `Demo-parol-2026`.

## Sahifalar

| Manzil | Vazifasi |
|---|---|
| `/` | Server side rendering |
| `/csr/` | User (client) side rendering |
| `/api/docs/` | Swagger |
| `/api/redoc/` | Redoc |
| `/admin/` | Admin panel |

Sahifalarni ko'rish uchun avval tizimga kirish kerak.

**SSR:** server tayyor HTML yuboradi. **CSR:** server bo'sh sahifa yuboradi, ma'lumotni JavaScript API dan olib chizadi.

## Ma'lumotlar bazasi

- **Bolim**: `nomi`
- **Murojaat**: `foydalanuvchi` (FK -> User), `bolim` (FK -> Bolim), `mavzu`, `matn`, `ilova`, `holat`, `yaratilgan`
- **Xabar**: `murojaat` (FK -> Murojaat), `muallif` (FK -> User), `matn`, `yuborilgan`

## API

Asosiy manzillar:

- `/api/bolimlar/`
- `/api/murojaatlar/`
- `/api/xabarlar/`

Maxsus amallar:

| Metod | Manzil | Vazifasi |
|---|---|---|
| POST | `/api/murojaatlar/{id}/holat/` | holatni o'zgartirish (admin) |
| GET | `/api/murojaatlar/{id}/yuklab-olish/` | ilovani yuklab olish |
| POST | `/api/xabarlar/` | murojaatga xabar yozish |

Filtr, qidiruv va tartiblash:

```
/api/murojaatlar/?bolim=1&holat=yangi&sana_dan=2026-01-01
/api/murojaatlar/?search=matn&ordering=-mavzu
```

Sahifalash: `?page=2`, sahifa hajmi: `?hajm=20` (odatda 10 ta).

## Kirish

| Metod | Manzil | Vazifasi |
|---|---|---|
| POST | `/api/auth/register/` | ro'yxatdan o'tish |
| GET, PATCH | `/api/auth/me/` | profil |
| POST | `/api/auth/token/` | Token olish |
| POST | `/api/auth/token/logout/` | Tokenni o'chirish |
| POST | `/api/auth/jwt/` | JWT olish |
| POST | `/api/auth/jwt/refresh/` | JWT ni yangilash |
| - | `/api-auth/login/` | Session (brauzer) |

Sarlavha ko'rinishi: `Authorization: Token <token>` yoki `Authorization: Bearer <access>`.

## Qoidalar

- Foydalanuvchi faqat o'z murojaatlarini, admin hammasini ko'radi.
- Admin javob yozsa, holat avtomatik "Jarayonda" bo'ladi.
- Yopilgan murojaatga xabar yozilmaydi.

## Mavzular qayerda

| Mavzu | Fayl |
|---|---|
| SSR va CSR | `murojaatlar/pages.py`, `templates/`, `static/js/csr.js` |
| Sozlamalar | `config/settings.py` |
| Model, Serializer, View | `murojaatlar/models.py`, `serializers.py`, `views.py` |
| Router | `murojaatlar/urls.py` |
| Token, session, JWT | `users/` |
| Ruxsatlar | `murojaatlar/permissions.py` |
| Filtr, qidiruv, tartiblash | `murojaatlar/filters.py`, `views.py` |
| Pagination | `murojaatlar/pagination.py` |
| Throttling | `config/settings.py`, `users/views.py` |
| Statik va yuklangan fayllar | `static/`, `murojaatlar/utils.py`, `validators.py` |
| Testlar | `murojaatlar/tests.py`, `users/tests.py` |
| Swagger, Redoc | `config/urls.py` |

## Testlar

```
python manage.py test
```

## Xavfsizlik

- Parol kuchi tekshiriladi. API orqali kirish va ro'yxatdan o'tish daqiqasiga 10 ta urinish bilan cheklangan (`/admin/` va `/api-auth/login/` sahifalariga bu cheklov ta'sir qilmaydi).
- Yuklangan faylning turi va hajmi (5 MB) tekshiriladi.
- Yuklangan fayllar ochiq manzilda turmaydi, ularni faqat ruxsati bor foydalanuvchi API orqali yuklab oladi.
- Serverga joylashda `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY` va `DJANGO_ALLOWED_HOSTS` muhit o'zgaruvchilari beriladi. Shunda HTTPS va cookie himoyasi ham yoqiladi.
