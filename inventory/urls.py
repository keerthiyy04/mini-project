from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    # Product URLs
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:id>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:id>/', views.delete_product, name='delete_product'),

    # Category URLs
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.category_add, name='add_category'),
    path('categories/edit/<int:id>/', views.category_edit, name='edit_category'),
    path('categories/delete/<int:id>/', views.category_delete, name='delete_category'),

    # Purchase URLs
    path('purchases/', views.purchase_list, name='purchase_list'),
    path('purchases/add/', views.add_purchase, name='add_purchase'),
    path('purchases/edit/<int:id>/', views.edit_purchase, name='edit_purchase'),
    path('purchases/delete/<int:id>/', views.delete_purchase, name='delete_purchase'),

    # Sale URLs
    path('sales/', views.sales_list, name='sales_list'),
    path('sales/add/', views.add_sale, name='add_sale'),
    path('sales/edit/<int:id>/', views.edit_sales, name='edit_sales'),
    path('sales/delete/<int:id>/', views.delete_sale, name='delete_sale'),

    # Reports
    path('reports/', views.reports, name='reports'),

    # Login / Logout
    path('login/', views.custom_login, name='login'),
    path('logout/', views.custom_logout, name='logout'),
]











