
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('profile/', views.profile_view, name='my_profile'),
    path('settings/', views.account_settings_view, name='account_settings'),

    path('school-settings/', views.school_settings_view, name='school_settings'
    ),
    path(
    'contact-admin/',
    views.contact_admin_view,
    name='contact_admin'
),

]
