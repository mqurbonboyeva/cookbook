import random

from django.shortcuts import render

from recipes.models import Category, Favorite, Recipe


def home(request):
    all_ids = list(Recipe.objects.values_list('id', flat=True))
    featured_ids = random.sample(all_ids, min(4, len(all_ids)))
    featured = list(Recipe.objects.filter(id__in=featured_ids).select_related('category'))
    latest = list(Recipe.objects.select_related('category').order_by('-created_at')[:8])

    favorites = []
    if request.user.is_authenticated:
        favs = (Favorite.objects.filter(user=request.user)
                .select_related('recipe__category')[:4])
        favorites = [f.recipe for f in favs]
        fav_ids = set(Favorite.objects.filter(user=request.user)
                      .values_list('recipe_id', flat=True))
        for group in (featured, latest, favorites):
            for r in group:
                r.is_fav = r.id in fav_ids

    return render(request, 'home.html', {
        'categories': Category.objects.all(),
        'featured': featured,
        'latest': latest,
        'favorites': favorites,
    })