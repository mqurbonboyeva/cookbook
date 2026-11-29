from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import IngredientFormSet, RecipeForm, StepFormSet
from .models import Category, Favorite, Recipe


def _with_favorites(recipes, user):
    fav_ids = set(Favorite.objects.filter(user=user).values_list('recipe_id', flat=True))
    for r in recipes:
        r.is_fav = r.id in fav_ids
    return recipes


@login_required
def recipe_list(request):
    qs = Recipe.objects.select_related('category', 'author')

    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    time = request.GET.get('time', '')
    difficulty = request.GET.get('difficulty', '')

    if q:
        qs = qs.filter(title__icontains=q)
    if category:
        qs = qs.filter(category__slug=category)
    if time == '15':
        qs = qs.filter(prep_time__lte=15)
    elif time == '30':
        qs = qs.filter(prep_time__lte=30)
    elif time == '60':
        qs = qs.filter(prep_time__lte=60)
    elif time == '60+':
        qs = qs.filter(prep_time__gt=60)
    if difficulty in ('easy', 'medium', 'hard'):
        qs = qs.filter(difficulty=difficulty)

    page_obj = Paginator(qs, 12).get_page(request.GET.get('page'))
    _with_favorites(page_obj.object_list, request.user)

    params = request.GET.copy()
    params.pop('page', None)

    return render(request, 'recipes/recipe_list.html', {
        'page_obj': page_obj,
        'categories': Category.objects.all(),
        'filters': {'q': q, 'category': category,
                    'time': time, 'difficulty': difficulty},
        'querystring': params.urlencode(),
    })


@login_required
def recipe_create(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        ing_fs = IngredientFormSet(request.POST, prefix='ing')
        step_fs = StepFormSet(request.POST, prefix='step')
        if form.is_valid() and ing_fs.is_valid() and step_fs.is_valid():
            with transaction.atomic():
                recipe = form.save(commit=False)
                recipe.author = request.user
                recipe.save()
                ing_fs.instance = recipe
                step_fs.instance = recipe
                ing_fs.save()
                step_fs.save()
            messages.success(request, "Retsept saqlandi.")
            return redirect('recipes:detail', pk=recipe.pk)
        messages.error(request, "Formadagi xatolarni tuzating.")
    else:
        form = RecipeForm()
        ing_fs = IngredientFormSet(prefix='ing')
        step_fs = StepFormSet(prefix='step')
    return render(request, 'recipes/recipe_form.html', {
        'form': form, 'ing_fs': ing_fs, 'step_fs': step_fs,
        'title': "Yangi retsept"})


@login_required
def recipe_edit(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.author != request.user:
        raise PermissionDenied
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        ing_fs = IngredientFormSet(request.POST, instance=recipe, prefix='ing')
        step_fs = StepFormSet(request.POST, instance=recipe, prefix='step')
        if form.is_valid() and ing_fs.is_valid() and step_fs.is_valid():
            with transaction.atomic():
                form.save()
                ing_fs.save()
                step_fs.save()
            messages.success(request, "Retsept yangilandi.")
            return redirect('recipes:detail', pk=recipe.pk)
        messages.error(request, "Formadagi xatolarni tuzating.")
    else:
        form = RecipeForm(instance=recipe)
        ing_fs = IngredientFormSet(instance=recipe, prefix='ing')
        step_fs = StepFormSet(instance=recipe, prefix='step')
    return render(request, 'recipes/recipe_form.html', {
        'form': form, 'ing_fs': ing_fs, 'step_fs': step_fs,
        'title': "Retseptni tahrirlash"})


@login_required
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.author != request.user:
        raise PermissionDenied
    if request.method == 'POST':
        recipe.delete()
        messages.success(request, "Retsept o'chirildi.")
        return redirect('recipes:list')
    return render(request, 'recipes/recipe_confirm_delete.html', {'recipe': recipe})


@login_required
def recipe_detail(request, pk):
    recipe = get_object_or_404(
        Recipe.objects.select_related('author', 'category')
        .prefetch_related('recipe_ingredients__ingredient', 'steps'),
        pk=pk,
    )
    recipe.is_fav = Favorite.objects.filter(
        user=request.user, recipe=recipe).exists()
    return render(request, 'recipes/recipe_detail.html', {'recipe': recipe})


@login_required
@require_POST
def favorite_toggle(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    fav, created = Favorite.objects.get_or_create(
        user=request.user, recipe=recipe)
    if created:
        messages.success(request, "Sevimlilarga qo'shildi.")
    else:
        fav.delete()
        messages.info(request, "Sevimlilardan olib tashlandi.")
    next_url = request.POST.get('next', '')
    if next_url.startswith('/') and not next_url.startswith('//'):
        return redirect(next_url)
    return redirect('recipes:list')


@login_required
def favorite_list(request):
    favs = (Favorite.objects.filter(user=request.user)
            .select_related('recipe__category'))
    recipes = [f.recipe for f in favs]
    for r in recipes:
        r.is_fav = True
    return render(request, 'recipes/favorites.html', {'recipes': recipes})