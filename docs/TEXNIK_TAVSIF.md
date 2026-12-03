# CookBook: texnik tavsif

## 1. Arxitektura

Loyiha Django 5.2 da yozilgan va uchta ilovadan iborat. Bu ajratish har bir ilovaning vazifasini aniq qiladi.

- **accounts**: foydalanuvchi modeli, ro'yxatdan o'tish, kirish va profil.
- **recipes**: kategoriyalar, retseptlar, masalliqlar, bosqichlar, sevimlilar; katalog, qidiruv va filtrlar.
- **planner**: haftalik ovqatlanish rejasi va xaridlar ro'yxati.
- **config**: sozlamalar, asosiy URL'lar va bosh sahifa.

So'rov yo'li: URL (`urls.py`) → view (`views.py`) → model (ORM, SQLite) → shablon (`templates/`) → HTML javob. Umumiy ko'rinish `base.html` da, qolgan sahifalar uni kengaytiradi. Dizayn Bootstrap 5 va bitta maxsus `style.css` fayli bilan qilingan; to'rtta rang ishlatilgan: #FAF6EE, #4A7C59, #B08A5B, #333333.

## 2. Ma'lumotlar bazasi jadvallari

| Jadval | Vazifasi | Asosiy maydonlar va bog'lanishlar |
|---|---|---|
| User | Foydalanuvchi | email (unikal, kirish uchun), ism, familiya, parol |
| Category | Taom kategoriyasi | nom, slug (unikal), ikonka |
| Recipe | Retsept | muallif (User), kategoriya, nom, rasm, tavsif, tayyorlash vaqti, porsiya, murakkablik |
| Ingredient | Masalliq nomlari lug'ati | nom (unikal, kichik harfda saqlanadi) |
| RecipeIngredient | Retseptdagi masalliq | retsept, masalliq, miqdor (Decimal), birlik |
| RecipeStep | Tayyorlash bosqichi | retsept, tartib raqami, matn |
| Favorite | Sevimli retsept | foydalanuvchi, retsept; bir juftlik bir marta |
| MealPlan | Haftalik reja yozuvi | foydalanuvchi, retsept, sana, ovqat vaqti |
| ShoppingItem | Xarid elementi | foydalanuvchi, nom, miqdor, birlik, sotib olindi, qo'lda qo'shilgan, hafta boshi |

Bog'lanishlar: bitta foydalanuvchining ko'p retsepti bo'ladi; bitta kategoriyada ko'p retsept; retsept ko'p masalliq va bosqichdan iborat. Masalliq va retsept orasidagi ko'p-ko'pga bog'lanish `RecipeIngredient` jadvali orqali amalga oshirilgan, chunki har bir bog'lanishda miqdor va birlik ham saqlanadi.

## 3. Asosiy qarorlar va ularning sababi

1. **Kirish email orqali.** `AbstractUser` kengaytirilib, `username` olib tashlangan va `email` kirish maydoni qilingan. Sabab: foydalanuvchiga eslab qolish osonroq. Loyiha boshida qilindi, chunki keyin foydalanuvchi modelini almashtirish qiyin.
2. **Masalliqlar alohida jadvalda.** Nom kichik harfga o'tkazilib, unikal saqlanadi, shuning uchun "Un" va "un" ikki xil masalliq bo'lib qolmaydi. Bu xaridlar ro'yxatida bir xil masalliqlarni to'g'ri birlashtirish uchun kerak.
3. **Cheklovlar ma'lumotlar bazasi darajasida.** `UniqueConstraint`: bir retsept bir foydalanuvchi uchun bir marta sevimli bo'ladi; reja jadvalida bir sana va ovqat vaqtiga bitta retsept qo'yiladi. Sabab: xatoni faqat formaga ishonmay, bazaning o'zi ham to'sadi.
4. **`PROTECT` va `CASCADE`.** Kategoriya o'chirilganda retseptlar yo'qolmasligi uchun `PROTECT`; foydalanuvchi o'chirilsa uning retseptlari ham o'chadi (`CASCADE`).
5. **Ruxsatlar.** Retseptni faqat muallifi tahrirlaydi va o'chiradi, boshqalarga 403 sahifasi chiqadi. Tizimga kirmagan foydalanuvchi himoyalangan sahifalardan kirish sahifasiga yo'naltiriladi.
6. **Retsept formasi.** Masalliqlar va bosqichlar uchun `inline formset` ishlatilgan, JavaScript esa "+ Qo'shish" tugmalari bilan yangi qator qo'shadi. Sabab: bitta sahifada butun retseptni kiritish.
7. **Xaridlar ro'yxati.** `planner/shopping.py` haftalik rejadagi retseptlar masalliqlarini jamlaydi. Birliklar asosiy birlikka keltiriladi (kg → g, l → ml), shunda 1 kg va 500 g un 1500 g bo'lib qo'shiladi, keyin chiroyli ko'rinishga qaytariladi. Qo'lda qo'shilgan mahsulotlar (`is_manual`) ro'yxat qayta yaratilganda o'chmaydi.
8. **Katalog.** Qidiruv va filtrlar GET parametrlari orqali ishlaydi, sahifalash 12 tadan; sahifa almashganda filtrlar saqlanadi.
9. **Sozlamalar muhit o'zgaruvchilarida.** `SECRET_KEY` va `DEBUG` kodda emas, serverning muhit o'zgaruvchilaridan o'qiladi. Sabab: maxfiy kalit GitHub'ga tushmasligi kerak.
10. **Testlar.** 13 ta avtomatik test (accounts, recipes, planner) asosiy mantiqni tekshiradi: ro'yxatdan o'tish, ruxsatlar, sevimlilar, birliklarni birlashtirish.

## 4. Duch kelingan qiyinchiliklar

- **Windows'da `pip.exe` bloklangan edi.** Yechim: `python -m pip` va `python -m django` orqali ishlatish.
- **Sozlamalarda xatolar:** `INSTALLED_APPS` takrorlangan, `TEMPLATES` ichida `DIRS` ko'rsatilmagan, natijada `TemplateDoesNotExist` chiqdi. Fayl qayta yozilib tuzatildi.
- **Fayllar noto'g'ri papkalarga tushib qolgan** (shablonlar, fixtures). Papka tuzilishini to'g'rilash orqali hal qilindi.
- **Rasm yuklash xatosi.** Rasm formati yoki buzilgan fayl tufayli "To'g'ri rasmni yuklang" xatosi chiqdi. Yechim: toza PNG/JPG ishlatish, `FileExtensionValidator` va 3 MB cheklov.
- **PythonAnywhere'ga joylashtirish.** Akkaunt nomi kutilgandan boshqacha chiqdi, `ALLOWED_HOSTS` da noto'g'ri domen qolgan edi, `/static/` va `/media/` yo'llari noto'g'ri ustunga yozilgan edi. Barchasi Web sahifasi va Error log orqali topib tuzatildi.

## 5. Texnologiyalar

Python 3, Django 5.2, SQLite, Pillow, Bootstrap 5.3 va Bootstrap Icons (CDN), Inter shrifti, JavaScript (formset qatorlari), Git va GitHub, PythonAnywhere.