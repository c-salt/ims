from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('equipment/', views.equipment_list, name='equipment_list'),
    path('equipment/<int:pk>/', views.equipment_detail, name='equipment_detail'),

    # User actions
    path('equipment/<int:pk>/request/', views.request_checkout, name='request_checkout'),

    # Staff-only actions
    path('checkout/<int:pk>/checkin/', views.checkin_item, name='checkin_item'),
    path('requests/', views.request_list, name='request_list'),
    path('requests/<int:pk>/approve/', views.approve_request, name='approve_request'),
    path('requests/<int:pk>/deny/', views.deny_request, name='deny_request'),
]