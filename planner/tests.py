from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from recipes.models import Category, Recipe
from recipes.tests import make_image

from .models import MealPlan
from .shopping import merge_ingredients, pretty


def ri(name, qty, unit):
    return SimpleNamespace(
        ingredient=SimpleNamespace(name=name), quantity=Decimal(qty), unit=unit)


class MergeTests(SimpleTestCase):
    def test_same_unit_sum(self):
        t = merge_ingredients([ri('piyoz', 2, 'dona'), ri('piyoz', 1, 'dona'), ri('piyoz', 1, 'dona')])
        self.assertEqual(t[('piyoz', 'dona')], Decimal(4))

    def test_g_and_kg(self):
        t = merge_ingredients([ri('guruch', 500, 'g'), ri('guruch', 1, 'kg')])
        self.assertEqual(t[('guruch', 'g')], Decimal(1500))
        self.assertEqual(pretty(Decimal(1500), 'g'), (Decimal('1.5'), 'kg'))

    def test_incompatible_units_separate(self):
        t = merge_ingredients([ri('piyoz', 2, 'dona'), ri('piyoz', 100, 'g')])
        self.assertEqual(len(t), 2)


@override_settings(MEDIA_ROOT='/tmp/cookbook_test_media')
class PlannerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='p@example.com', password='Cook2026book',
            first_name='P', last_name='U')
        cat = Category.objects.create(name='Tushlik', slug='tushlik')
        self.r1 = Recipe.objects.create(
            author=self.user, category=cat, title='Osh', image=make_image(),
            description='x', prep_time=60, servings=4, difficulty='easy')
        self.r2 = Recipe.objects.create(
            author=self.user, category=cat, title='Mastava', image=make_image(),
            description='x', prep_time=60, servings=4, difficulty='easy')
        self.client.login(email='p@example.com', password='Cook2026book')

    def test_slot_holds_single_recipe(self):
        data = {'date': '2026-11-23', 'meal_type': 'lunch'}
        self.client.post(reverse('planner:set'), {**data, 'recipe': self.r1.pk})
        self.client.post(reverse('planner:set'), {**data, 'recipe': self.r2.pk})
        plans = MealPlan.objects.filter(user=self.user, date=date(2026, 11, 23), meal_type='lunch')
        self.assertEqual(plans.count(), 1)
        self.assertEqual(plans.first().recipe, self.r2)