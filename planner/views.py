from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from recipes.models import Recipe, RecipeIngredient

from .models import MealPlan, ShoppingItem
from .shopping import merge_ingredients, pretty

DAY_NAMES = ['Dushanba', 'Seshanba', 'Chorshanba', 'Payshanba',
             'Juma', 'Shanba', 'Yakshanba']


def _monday(value):
    try:
        d = datetime.strptime(value, '%Y-%m-%d').date()
    except (TypeError, ValueError):
        d = date.today()
    return d - timedelta(days=d.weekday())


def _week_url(week_start):
    return f"{reverse('planner:index')}?week={week_start.isoformat()}"


def _shopping_url(week_start):
    return f"{reverse('planner:shopping')}?week={week_start.isoformat()}"


# ---------- Haftalik reja ----------

@login_required
def planner_index(request):
    week_start = _monday(request.GET.get('week'))
    days = [week_start + timedelta(days=i) for i in range(7)]

    plans = (MealPlan.objects
             .filter(user=request.user, date__range=(days[0], days[-1]))
             .select_related('recipe'))
    grid = {(p.date, p.meal_type): p for p in plans}

    rows = []
    for i, d in enumerate(days):
        slots = []
        for code, label in MealPlan.MealType.choices:
            slots.append({'code': code, 'label': label,
                          'plan': grid.get((d, code))})
        rows.append({'date': d, 'name': DAY_NAMES[i],
                     'is_today': d == date.today(), 'slots': slots})

    return render(request, 'planner/index.html', {
        'rows': rows,
        'week_start': week_start,
        'week_end': days[-1],
        'prev_week': (week_start - timedelta(days=7)).isoformat(),
        'next_week': (week_start + timedelta(days=7)).isoformat(),
        'recipes': Recipe.objects.order_by('title'),
        'has_any': bool(grid),
    })


@login_required
@require_POST
def planner_set(request):
    recipe = get_object_or_404(Recipe, pk=request.POST.get('recipe'))
    meal_type = request.POST.get('meal_type')
    if meal_type not in MealPlan.MealType.values:
        messages.error(request, "Ovqatlanish vaqti noto'g'ri.")
        return redirect('planner:index')
    try:
        plan_date = datetime.strptime(request.POST.get('date', ''), '%Y-%m-%d').date()
    except ValueError:
        messages.error(request, "Sana noto'g'ri.")
        return redirect('planner:index')

    MealPlan.objects.update_or_create(
        user=request.user, date=plan_date, meal_type=meal_type,
        defaults={'recipe': recipe})
    messages.success(request, "Rejaga qo'shildi.")
    return redirect(_week_url(plan_date - timedelta(days=plan_date.weekday())))


@login_required
@require_POST
def planner_remove(request, pk):
    plan = get_object_or_404(MealPlan, pk=pk, user=request.user)
    week_start = plan.date - timedelta(days=plan.date.weekday())
    plan.delete()
    messages.info(request, "Rejadan olib tashlandi.")
    return redirect(_week_url(week_start))


# ---------- Xaridlar ro'yxati ----------

@login_required
def shopping_index(request):
    week_start = _monday(request.GET.get('week'))
    items = ShoppingItem.objects.filter(user=request.user, week_start=week_start)
    return render(request, 'planner/shopping.html', {
        'items': items,
        'week_start': week_start,
        'week_end': week_start + timedelta(days=6),
    })


@login_required
@require_POST
def shopping_generate(request):
    week_start = _monday(request.POST.get('week'))
    week_end = week_start + timedelta(days=6)

    plans = list(MealPlan.objects.filter(
        user=request.user, date__range=(week_start, week_end)))

    # bir retsept rejada necha marta bo'lsa, masalliqlari ham shuncha marta
    counts = {}
    for p in plans:
        counts[p.recipe_id] = counts.get(p.recipe_id, 0) + 1

    ris = (RecipeIngredient.objects
           .filter(recipe_id__in=list(counts))
           .select_related('ingredient'))
    expanded = []
    for ri in ris:
        expanded.extend([ri] * counts[ri.recipe_id])

    totals = merge_ingredients(expanded)

    # avtomatik qatorlarni yangilaymiz, qo'lda qo'shilganlarga tegmaymiz
    auto = ShoppingItem.objects.filter(
        user=request.user, week_start=week_start, is_manual=False)
    old_bought = {(i.name, i.unit): i.is_bought for i in auto}
    auto.delete()

    for (name, unit), qty in sorted(totals.items()):
        shown_qty, shown_unit = pretty(qty, unit)
        ShoppingItem.objects.create(
            user=request.user, week_start=week_start,
            name=name, quantity=shown_qty, unit=shown_unit,
            is_bought=old_bought.get((name, shown_unit), False),
            is_manual=False)

    if not totals:
        messages.info(request, "Bu hafta rejasi bo'sh: ro'yxat uchun retsept qo'shing.")
    else:
        messages.success(request, "Xaridlar ro'yxati yangilandi.")
    return redirect(_shopping_url(week_start))


@login_required
@require_POST
def shopping_toggle(request, pk):
    item = get_object_or_404(ShoppingItem, pk=pk, user=request.user)
    item.is_bought = not item.is_bought
    item.save(update_fields=['is_bought'])
    return redirect(_shopping_url(item.week_start))


@login_required
@require_POST
def shopping_add(request):
    week_start = _monday(request.POST.get('week'))
    name = request.POST.get('name', '').strip()
    unit = request.POST.get('unit', '').strip()
    try:
        qty = Decimal(request.POST.get('quantity', '').replace(',', '.'))
    except InvalidOperation:
        qty = None
    if not name or qty is None or qty <= 0:
        messages.error(request, "Mahsulot nomi va miqdorini to'g'ri kiriting.")
    else:
        ShoppingItem.objects.create(
            user=request.user, week_start=week_start, name=name.lower(),
            quantity=qty, unit=unit, is_manual=True)
        messages.success(request, "Mahsulot qo'shildi.")
    return redirect(_shopping_url(week_start))


@login_required
@require_POST
def shopping_delete(request, pk):
    item = get_object_or_404(ShoppingItem, pk=pk, user=request.user)
    week_start = item.week_start
    item.delete()
    return redirect(_shopping_url(week_start))