from django import forms
from django.forms import inlineformset_factory

from .models import Ingredient, Recipe, RecipeIngredient, RecipeStep


class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = ('title', 'image', 'category', 'description',
                  'prep_time', 'servings', 'difficulty')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'prep_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'servings': forms.NumberInput(attrs={'class': 'form-control'}),
            'difficulty': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if len(title) < 3:
            raise forms.ValidationError("Taom nomi kamida 3 belgidan iborat bo'lsin.")
        return title

    def clean_description(self):
        text = self.cleaned_data['description'].strip()
        if len(text) > 500:
            raise forms.ValidationError("Tavsif 500 belgidan oshmasligi kerak.")
        return text


class RecipeIngredientForm(forms.ModelForm):
    name = forms.CharField(
        label='Masalliq', max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masalan: guruch'}))

    class Meta:
        model = RecipeIngredient
        fields = ('quantity', 'unit')
        widgets = {
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unit': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['name'].initial = self.instance.ingredient.name

    def save(self, commit=True):
        obj = super().save(commit=False)
        name = self.cleaned_data['name'].strip().lower()
        ingredient, _ = Ingredient.objects.get_or_create(name=name)
        obj.ingredient = ingredient
        if commit:
            obj.save()
        return obj


class RecipeStepForm(forms.ModelForm):
    class Meta:
        model = RecipeStep
        fields = ('order', 'text')
        widgets = {
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


IngredientFormSet = inlineformset_factory(
    Recipe, RecipeIngredient, form=RecipeIngredientForm,
    extra=1, can_delete=True, min_num=1, validate_min=True)

StepFormSet = inlineformset_factory(
    Recipe, RecipeStep, form=RecipeStepForm,
    extra=1, can_delete=True, min_num=1, validate_min=True)