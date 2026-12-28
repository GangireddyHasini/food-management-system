from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.db.models import Q
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.tokens import default_token_generator
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.db import transaction
from .models import Category, Food, CartItem, Review, OrderItem, Order
import json

User = get_user_model()

# ✅ LOGIN
def loginpage(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('index')
        messages.error(request, 'Invalid username or password')
    return render(request, 'login.html')


# ✅ SIGNUP
def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        email = request.POST.get('email', '')
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if password1 != password2:
            messages.info(request, 'Passwords do not match')
            return redirect('signup')

        if User.objects.filter(email=email).exists():
            messages.info(request, 'Email already exists')
        elif User.objects.filter(username=username).exists():
            messages.info(request, 'Username already exists')
        else:
            user = User.objects.create_user(username=username, email=email, password=password1)
            user.save()

            send_mail(
                subject='Welcome to DigiDine! 🍽️',
                message=f'Hi {username}, welcome to DigiDine! Enjoy ordering your favorite meals!',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=True,
            )

            messages.success(request, 'Signup successful! Please log in.')
            return redirect('login')
    return render(request, 'signup.html')


# ✅ LOGOUT
def logout_view(request):
    logout(request)
    return redirect('index')


# ✅ HOME
def index(request):
    categories = Category.objects.all()
    foods = [Food.objects.filter(category=c).first() for c in categories if Food.objects.filter(category=c).exists()]
    context = {
        'foods': foods,
        'cart_count': CartItem.objects.filter(user=request.user).count() if request.user.is_authenticated else 0
    }
    return render(request, 'index.html', context)


# ✅ MENU
def menu(request):
    categories = Category.objects.all()
    selected_category = request.GET.get('category', '')
    search_query = request.GET.get('search', '')

    if search_query:
        foods = Food.objects.filter(Q(name__icontains=search_query) | Q(description__icontains=search_query))
    elif selected_category:
        foods = Food.objects.filter(category__name=selected_category)
    else:
        foods = Food.objects.all()

    cart_count = CartItem.objects.filter(user=request.user).count() if request.user.is_authenticated else 0

    return render(request, 'menu.html', {
        'categories': categories,
        'foods': foods,
        'cart_count': cart_count,
        'search_query': search_query,
    })


# ✅ FOOD DETAIL
def food_detail(request, food_id):
    food = get_object_or_404(Food, id=food_id)
    reviews = Review.objects.filter(food=food)
    related_foods = Food.objects.filter(category=food.category).exclude(id=food.id)[:4]
    cart_count = CartItem.objects.filter(user=request.user).count() if request.user.is_authenticated else 0
    return render(request, 'food-detail.html', {
        'food': food,
        'reviews': reviews,
        'related_foods': related_foods,
        'cart_count': cart_count,
    })


# ✅ ADD TO CART
@login_required
def add_to_cart(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body) if request.headers.get('Content-Type') == 'application/json' else request.POST
            food_id = data.get("food_id")
            quantity = int(data.get("quantity", 1))

            food = get_object_or_404(Food, id=food_id)
            cart_item, created = CartItem.objects.get_or_create(user=request.user, food=food)
            cart_item.quantity = cart_item.quantity + quantity if not created else quantity
            cart_item.save()

            cart_count = CartItem.objects.filter(user=request.user).count()
            return JsonResponse({"success": True, "message": f"{food.name} added to your cart!", "cart_count": cart_count})
        except Exception as e:
            return JsonResponse({"success": False, "message": "Error adding item.", "error": str(e)}, status=500)
    return JsonResponse({"success": False, "message": "Invalid request."}, status=405)


# ✅ UPDATE CART
@login_required
def update_cart(request):
    if request.method == "POST":
        item_id = request.POST.get("item_id")
        quantity = int(request.POST.get("quantity", 1))
        cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
        cart_item.quantity = quantity
        cart_item.save()

        cart_items = CartItem.objects.filter(user=request.user)
        subtotal = sum(item.food.price * item.quantity for item in cart_items)
        delivery_fee = 30 if subtotal > 0 else 0
        total = subtotal + delivery_fee

        return JsonResponse({
            "success": True,
            "subtotal": float(subtotal),
            "total": float(total)
        })
    return JsonResponse({"success": False, "message": "Invalid request"}, status=400)


# ✅ REMOVE CART ITEM
@login_required
def remove_cart(request):
    if request.method == "POST":
        item_id = request.POST.get("item_id")
        cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
        cart_item.delete()

        cart_items = CartItem.objects.filter(user=request.user)
        subtotal = sum(item.food.price * item.quantity for item in cart_items)
        delivery_fee = 30 if subtotal > 0 else 0
        total = subtotal + delivery_fee

        return JsonResponse({
            "success": True,
            "subtotal": float(subtotal),
            "total": float(total)
        })
    return JsonResponse({"success": False, "message": "Invalid request"}, status=400)


# ✅ CART VIEW
@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    subtotal = sum(item.food.price * item.quantity for item in cart_items)
    delivery_fee = 30 if subtotal > 0 else 0
    total = subtotal + delivery_fee
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'total': total,
        'cart_count': cart_items.count()
    })


# ✅ CHECKOUT
@login_required
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('cart_view')

    subtotal = sum(item.food.price * item.quantity for item in cart_items)
    delivery_fee = 30 if subtotal > 0 else 0
    total = subtotal + delivery_fee
    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'total': total,
        'cart_count': cart_items.count()
    })


# ✅ PLACE ORDER
@csrf_exempt
@login_required
@transaction.atomic
def place_order(request):
    if request.method == 'POST':
        full_name = request.POST.get('fullName')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        zip_code = request.POST.get('zip')
        country = request.POST.get('country')
        payment_method = request.POST.get('payment')

        if not all([full_name, email, phone, address, city, zip_code, country]):
            messages.error(request, "Please fill in all required fields.")
            return redirect('checkout')

        cart_items = CartItem.objects.filter(user=request.user)
        if not cart_items.exists():
            messages.warning(request, "Your cart is empty.")
            return redirect('menu')

        subtotal = sum(item.food.price * item.quantity for item in cart_items)
        delivery_fee = 30
        total = subtotal + delivery_fee

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            address=address,
            city=city,
            country=country,
            zip_code=zip_code,
            phone=phone,
            total_price=total,
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                food=item.food,
                quantity=item.quantity,
                price=item.food.price,
            )

        cart_items.delete()

        messages.success(request, "Your order has been placed successfully!")
        return redirect('order_success')

    return redirect('checkout')


# ✅ ORDER SUCCESS
def order_success(request):
    return render(request, 'order-success.html')


# ✅ GET CART COUNT
@login_required
def get_cart_count(request):
    count = CartItem.objects.filter(user=request.user).count()
    return JsonResponse({'count': count})


# ✅ ORDER TRACKING VIEW
@login_required
def order_tracking_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'order_tracking.html', {'orders': orders})


# ✅ CANCEL ORDER
@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == 'Pending':
        order.status = 'Cancelled'
        order.save()
        messages.success(request, 'Order cancelled successfully.')
    else:
        messages.warning(request, 'Only pending orders can be cancelled.')
    return redirect('order_tracking')


# ✅ DASHBOARD
@login_required
def dashboard(request):
    return render(request, 'dashboard.html')


# ✅ USER PROFILE
@login_required
def userprofile(request):
    return render(request, 'user-profile.html')
