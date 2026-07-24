from django.urls import path
from . import views

app_name = 'inventaire'

urlpatterns = [
    path('', views.liste_sessions, name='liste'),
    path('nouvelle/', views.nouvelle_session, name='nouvelle'),
    path('<int:session_id>/', views.detail_session, name='detail'),
    path('<int:session_id>/cloturer/', views.cloturer, name='cloturer'),
    path('ligne/<int:ligne_id>/compter/', views.compter_ligne, name='compter'),
]