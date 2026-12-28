from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # 🌟 Main Pages
    path('', views.index, name='index'),

    # 👤 Authentication
    path('login/', views.loginpage, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup, name='signup'),

    # 🍽 Menu & Food Details
    path('menu/', views.menu, name='menu'),
    path('food/<int:food_id>/', views.food_detail, name='food_detail'),

    # 🛒 Cart Management
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart_view'),
    path('update-cart/', views.update_cart, name='update_cart'),
    path('remove-cart/', views.remove_cart, name='remove_cart'),
    path('get-cart-count/', views.get_cart_count, name='get_cart_count'),

    # 💳 Checkout & Orders
    path('checkout/', views.checkout, name='checkout'),
    path('place-order/', views.place_order, name='place_order'),
    path('order-success/', views.order_success, name='order_success'),

    # 🚚 Order Tracking
    path('order-tracking/', views.order_tracking_view, name='order_tracking'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),

    # 🧍‍♂️ User Dashboard & Profile
    path('dashboard/', views.dashboard, name='dashboard'),
    path('user-profile/', views.userprofile, name='userprofile'),

    # 🔐 Password Reset (optional)
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'),
        name='password_reset'
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'),
        name='password_reset_done'
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'),
        name='password_reset_confirm'
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'),
        name='password_reset_complete'
    ),
]
