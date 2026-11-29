import io

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from accounts.models import User

from .models import Category, Favorite, Recipe


def make_image(name='t.jpg'):
    buf = io.BytesIO()
    Image.new('RGB', (10, 10), 'green').save(buf, 'JPEG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/jpeg')


@override_settings(MEDIA_ROOT='/tmp/cookbook_test_media')
class RecipeTests(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name='Tushlik', slug='tushlik')
        self.cat2 = Category.objects.create(name='Salatlar', slug='salatlar')
        self.u1 = User.objects.create_user(
            email='u1@example.com', password='Cook2026book',
            first_name='U', last_name='One')
        self.u2 = User.objects.create_user(
            email='u2@example.com', password='Cook2026book',
            first_name='U', last_name='Two')

    def make_recipe(self, title='Osh', category=None, prep=90, diff='medium', author=None):
        return Recipe.objects.create(
            author=author or self.u1, category=category or self.cat,
            title=title, image=make_image(), description='tavsif',
            prep_time=prep, servings=4, difficulty=diff)

    def test_create_recipe_via_form(self):
        self.client.login(email='u1@example.com', password='Cook2026book')
        resp = self.client.post(reverse('recipes:create'), {
            'title': 'Osh', 'image': make_image(), 'category': self.cat.pk,
            'description': 'tavsif', 'prep_time': 90, 'servings': 6,
            'difficulty': 'medium',
            'ing-TOTAL_FORMS': 1, 'ing-INITIAL_FORMS': 0,
            'ing-MIN_NUM_FORMS': 1, 'ing-MAX_NUM_FORMS': 1000,
            'ing-0-name': 'guruch', 'ing-0-quantity': '1', 'ing-0-unit': 'kg',
            'step-TOTAL_FORMS': 1, 'step-INITIAL_FORMS': 0,
            'step-MIN_NUM_FORMS': 1, 'step-MAX_NUM_FORMS': 1000,
            'step-0-order': 1, 'step-0-text': 'Pishiring',
        })
        self.assertEqual(resp.status_code, 302)
        r = Recipe.objects.get(title='Osh')
        self.assertEqual(r.author, self.u1)
        self.assertEqual(r.recipe_ingredients.count(), 1)
        self.assertEqual(r.steps.count(), 1)

    def test_other_user_cannot_edit(self):
        r = self.make_recipe()
        self.client.login(email='u2@example.com', password='Cook2026book')
        resp = self.client.get(reverse('recipes:edit', args=[r.pk]))
        self.assertEqual(resp.status_code, 403)

    def test_other_user_cannot_delete(self):
        r = self.make_recipe()
        self.client.login(email='u2@example.com', password='Cook2026book')
        resp = self.client.post(reverse('recipes:delete', args=[r.pk]))
        self.assertEqual(resp.status_code, 403)
        self.assertTrue(Recipe.objects.filter(pk=r.pk).exists())

    def test_filters_combine(self):
        self.make_recipe('Osh', self.cat, 90, 'medium')
        self.make_recipe('Salat', self.cat2, 10, 'easy')
        self.client.login(email='u1@example.com', password='Cook2026book')
        resp = self.client.get(reverse('recipes:list'),
                               {'q': 'sal', 'category': 'salatlar', 'time': '15', 'difficulty': 'easy'})
        titles = [r.title for r in resp.context['page_obj']]
        self.assertEqual(titles, ['Salat'])
        resp = self.client.get(reverse('recipes:list'), {'q': 'osh', 'category': 'salatlar'})
        self.assertEqual(list(resp.context['page_obj']), [])

    def test_favorite_toggle_no_duplicate(self):
        r = self.make_recipe()
        self.client.login(email='u2@example.com', password='Cook2026book')
        self.client.post(reverse('recipes:favorite', args=[r.pk]))
        self.assertEqual(Favorite.objects.count(), 1)
        self.client.post(reverse('recipes:favorite', args=[r.pk]))
        self.assertEqual(Favorite.objects.count(), 0)

    def test_favorites_are_per_user(self):
        r = self.make_recipe()
        Favorite.objects.create(user=self.u1, recipe=r)
        self.client.login(email='u2@example.com', password='Cook2026book')
        resp = self.client.get(reverse('recipes:favorites'))
        self.assertEqual(resp.context['recipes'], [])