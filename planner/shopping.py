from collections import defaultdict
from decimal import Decimal

# birlik -> (asosiy birlik, ko'paytirgich)
TO_BASE = {
    'kg': ('g', Decimal(1000)),
    'g': ('g', Decimal(1)),
    'l': ('ml', Decimal(1000)),
    'ml': ('ml', Decimal(1)),
}


def merge_ingredients(recipe_ingredients):
    """RecipeIngredient ro'yxatini (nom, asosiy birlik) bo'yicha birlashtiradi."""
    totals = defaultdict(Decimal)
    for ri in recipe_ingredients:
        base_unit, k = TO_BASE.get(ri.unit, (ri.unit, Decimal(1)))
        totals[(ri.ingredient.name, base_unit)] += ri.quantity * k
    return totals


def pretty(quantity, unit):
    """1500 g -> (1.5, 'kg'); 2000 ml -> (2, 'l')."""
    if unit == 'g' and quantity >= 1000:
        return quantity / Decimal(1000), 'kg'
    if unit == 'ml' and quantity >= 1000:
        return quantity / Decimal(1000), 'l'
    return quantity, unit