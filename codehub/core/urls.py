from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.index, name = 'index'),
    path('register/', views.register, name = 'register'),
    path('login/', views.CustomLoginView.as_view(), name = 'login'),
    path('logout/', views.logout_view, name = 'logout'),
    path('profile/', views.profile, name = 'profile'),
    path('complete/<int:challenge_id>/', views.complete_challenge, name = 'complete_challenge'),
    path('uncomplete/<int:challenge_id>/', views.uncomplete_challenge, name='uncomplete_challenge'),
    path('create/', views.create_challenge, name = 'create_challenge')
]