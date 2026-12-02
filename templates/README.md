# CookBook — retseptlar platformasi

CookBook foydalanuvchilarga retseptlarni saqlash, haftalik ovqatlanish rejasini tuzish va reja asosida xaridlar ro'yxatini avtomatik yaratish imkonini beruvchi Django veb-ilovasi.

**Jonli sayt:** https://cookbook2.pythonanywhere.com
**Kod:** https://github.com/mqurbonboyeva/cookbook

## Imkoniyatlar

- Ro'yxatdan o'tish, kirish, chiqish va profil (elektron pochta orqali kirish)
- Retsept qo'shish, tahrirlash va o'chirish (masalliqlar va qadamlar bilan, rasm yuklash)
- Faqat muallif o'z retseptini o'zgartira oladi (boshqalarga 403)
- Katalog: nom bo'yicha qidiruv, kategoriya, tayyorlash vaqti va murakkablik filtrlari, sahifalash (12 tadan)
- Sevimli retseptlar
- Haftalik ovqatlanish rejasi (nonushta, tushlik, kechki ovqat)
- Xaridlar ro'yxati: reja asosida avtomatik yaratiladi, bir xil masalliqlar birlashtiriladi (kg → g, l → ml), qo'lda qo'shilganlar saqlanadi
- Maxsus 403, 404 va 500 sahifalari

## Texnologiyalar

Python 3, Django 5.2, SQLite, Pillow, Bootstrap 5.3 va Bootstrap Icons (CDN), Inter shrifti.

## Ma'lumotlar bazasi (ER-diagramma)

![ER-diagramma](docs/er-diagram.png)

## Skrinshotlar

| Bosh sahifa | Katalog |
|---|---|
| ![Bosh sahifa](docs/home.png) | ![Katalog](docs/catalog.png) |

| Retsept | Haftalik reja |
|---|---|
| ![Retsept](docs/recipe.png) | ![Haftalik reja](docs/planner.png) |

| Xaridlar | Profil |
|---|---|
| ![Xaridlar](docs/shopping.png) | ![Profil](docs/profile.png) |

## Mahalliy ishga tushirish

1. Loyihani yuklab oling:

```
git clone https://github.com/mqurbonboyeva/cookbook.git
cd cookbook
```

2. Virtual muhit yarating va yoqing (Windows):

```
python -m venv venv
venv\Scripts\activate
```

3. Kutubxonalarni o'rnating:

```
python -m pip install -r requirements.txt
```

4. Ma'lumotlar bazasini tayyorlang va kategoriyalarni yuklang:

```
python manage.py migrate
python manage.py loaddata categories
```

5. Administrator yarating va serverni ishga tushiring:

```
python manage.py createsuperuser
python manage.py runserver
```

Sayt: http://127.0.0.1:8000/

## Testlar

```
python manage.py test
```

13 ta avtomatik test (accounts, recipes, planner).

## Sozlamalar (muhit o'zgaruvchilari)

| O'zgaruvchi | Ma'nosi | Standart |
|---|---|---|
| `DJANGO_SECRET_KEY` | Maxfiy kalit | faqat ishlab chiqish uchun kalit |
| `DJANGO_DEBUG` | `1` yoqilgan, `0` o'chirilgan | `1` |

## Loyiha tuzilishi

```
config/      sozlamalar, asosiy URL va bosh sahifa
accounts/    foydalanuvchi, ro'yxatdan o'tish, profil
recipes/     retseptlar, kategoriyalar, sevimlilar
planner/     haftalik reja va xaridlar ro'yxati
templates/   umumiy andozalar (base, home, 403/404/500)
static/      CSS va favicon
docs/        ER-diagramma va skrinshotlar
```

## Joylashtirish

Sayt PythonAnywhere'da joylashtirilgan (Django, virtualenv, `collectstatic`, `/static/` va `/media/` xaritalari, `DJANGO_DEBUG=0`).

## Muallif

Munisa Qurbonboyeva