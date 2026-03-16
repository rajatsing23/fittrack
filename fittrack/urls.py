"""
URL configuration for fittrack project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from fitapp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('index/', views.index, name='index'),
    path('login/', views.login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('membership/', views.membership, name='membership'),
    path('profile_setup/', views.profile_setup, name='profile_setup'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('diets/', views.diets, name='diets'),
    path('progress/', views.progress, name='progress'),
    path('progresssave/', views.progresssave, name='progresssave'),
    path('about/', views.about, name='about'),
    path('diet/remove/<int:id>/', views.remove_diet, name='remove_diet'),
    path('recommended-workouts/', views.recommended_workouts, name='recommended_workouts'),
    path('workout/remove/<int:id>/', views.remove_workout, name='remove_workout'),

]
