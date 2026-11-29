from django.urls import path

from . import views

app_name = 'planner'

urlpatterns = [
    path('', views.planner_index, name='index'),
    path('set/', views.planner_set, name='set'),
    path('<int:pk>/remove/', views.planner_remove, name='remove'),
    path('shopping/', views.shopping_index, name='shopping'),
    path('shopping/generate/', views.shopping_generate, name='shopping_generate'),
    path('shopping/add/', views.shopping_add, name='shopping_add'),
    path('shopping/<int:pk>/toggle/', views.shopping_toggle, name='shopping_toggle'),
    path('shopping/<int:pk>/delete/', views.shopping_delete, name='shopping_delete'),
]