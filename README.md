# CookBook — Shaxsiy retseptlar web-platformasi

<1–2 gap: platforma nima uchun kerak va nimalarni qila oladi>

**Sayt:** https://cookbook2.pythonanywhere.com

## Imkoniyatlar
- Ro'yxatdan o'tish, kirish, profil
- Retsept qo'shish, tahrirlash, o'chirish (rasm bilan)
- Katalog: qidiruv, kategoriya, vaqt va murakkablik filtrlari, sahifalash
- Sevimli retseptlar
- Haftalik ovqatlanish rejasi (7 kun × 3 ovqat)
- Xaridlar ro'yxati (birliklarni birlashtirish bilan)

## Texnologiyalar
Python 3.12, Django 5.x, Bootstrap 5, SQLite, Pillow, Git/GitHub, PythonAnywhere

## Lokal ishga tushirish
```bash
git clone https://github.com/<GITHUB_USER>/cookbook.git
cd cookbook
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata categories
python manage.py createsuperuser
python manage.py runserver
```
Sayt: http://127.0.0.1:8000/

## Testlarni ishga tushirish
```bash
python manage.py test
```

## Loyiha tuzilmasi
<papkalar ro'yxati: config, accounts, recipes, planner, templates, static>

## Ma'lumotlar bazasi
ER-diagramma: `docs/er-diagram.png`

## Muallif
<ism-familiya, Qarshi, 2026>