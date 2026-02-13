from django.urls import path
from . import views

urlpatterns = [

    path('', views.admin_dashboard, name='admin_dashboard'),

    path('users/', views.admin_users, name='admin_users'),

    path('properties/', views.admin_properties, name='admin_properties'),

    path('inquiries/', views.admin_inquiries, name='admin_inquiries'),

    path('approve/<int:id>/', views.approve_property, name='approve_property'),
    path('admin-properties/', views.admin_properties, name='admin_properties'),

]   

