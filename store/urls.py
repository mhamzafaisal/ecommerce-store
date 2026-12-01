from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'store'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('category/<slug:category_slug>/', views.product_list, name='product_list_by_category'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('wishlist/', views.wishlist_detail, name='wishlist_detail'),
    path('wishlist/update/<int:product_id>/', views.wishlist_update, name='wishlist_update'),
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/stripe/webhook/', views.stripe_webhook, name='stripe_webhook'),
    path('order/<int:order_id>/cancel-payment/', views.cancel_stripe_payment, name='cancel_stripe_payment'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
    path('orders/', views.order_history, name='order_history'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='store/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
]
