from django.urls import path
from . import views


urlpatterns = [

    path('', views.home, name='home'),

    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('buyer-dashboard/', views.buyer_dashboard, name='buyer_dashboard'),
    path('seller-dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('add-property/', views.add_property, name='add_property'),
    path('edit-property/<int:pk>/', views.edit_property, name='edit_property'),
    path('delete-property/<int:pk>/', views.delete_property, name='delete_property'),
    path('property/<int:pk>/', views.property_detail, name='property_detail'),
    path('send-inquiry/<int:pk>/', views.send_inquiry, name='send_inquiry'),
    path('seller/inquiries/', views.seller_inquiries, name='seller_inquiries'),
    path('inquiry/<int:id>/', views.view_inquiry, name='view_inquiry'),

    # path('inquiry/<int:pk>/', views.send_inquiry, name='send_inquiry'),
    # path('inquiry/<int:id>/', views.view_inquiry, name='view_inquiry'),
    # path('seller/inquiries/', views.seller_inquiries, name='seller_inquiries'),

]   
