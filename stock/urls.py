from django.urls import path
from . import views

app_name = 'stock'

urlpatterns = [
    path('reception/', views.reception_stock, name='reception'),
]