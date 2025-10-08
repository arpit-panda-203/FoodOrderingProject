from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .models import Category, MenuItem, Cart, CartItem, Order, OrderItem, Feedback
from .forms import CheckoutForm, FeedbackForm, CustomUserCreationForm
from django.contrib import messages
from decimal import Decimal
from django.http import JsonResponse, HttpResponseBadRequest

def home(request):
    categories = Category.objects.all()
    featured = MenuItem.objects.all()[:4]
    return render(request, "home.html", {"categories": categories, "featured": featured})

def menu(request):
    categories = Category.objects.all()
    items = MenuItem.objects.all()
    return render(request, "menu.html", {"categories": categories, "items": items})

@login_required
def user_cart(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return render(request, "cart.html", {"cart": cart})

@login_required
def add_to_cart(request, item_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")
    menu_item = get_object_or_404(MenuItem, id=item_id)
    qty = int(request.POST.get("quantity", 1))
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, menu_item=menu_item)
    if not created:
        cart_item.quantity += qty
    else:
        cart_item.quantity = qty
    cart_item.save()
    messages.success(request, f"Added {menu_item.name} to cart.")
    return redirect("menu")

@login_required
def update_cart_item(request, cart_item_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
    qty = int(request.POST.get("quantity", 1))
    if qty <= 0:
        cart_item.delete()
    else:
        cart_item.quantity = qty
        cart_item.save()
    return redirect("cart")

@login_required
def remove_cart_item(request, cart_item_id):
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
    cart_item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect("cart")

@login_required
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user)
    if cart.items.count() == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect("menu")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            address = form.cleaned_data["address"]
            total = cart.total_price()
            order = Order.objects.create(user=request.user, total_price=Decimal(total), address=address)
            for ci in cart.items.all():
                OrderItem.objects.create(order=order, menu_item=ci.menu_item, quantity=ci.quantity)
            
            cart.items.all().delete()
            messages.success(request, "Order placed successfully.")
            return redirect("order_success")
    else:
        form = CheckoutForm()
    return render(request, "checkout.html", {"cart": cart, "form": form})

def order_success(request):
    return render(request, "order_success.html")

@login_required
def leave_feedback(request):
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            Feedback.objects.create(user=request.user, message=form.cleaned_data["message"], rating=form.cleaned_data["rating"])
            messages.success(request, "Thanks for your feedback!")
            return redirect("home")
    else:
        form = FeedbackForm()
    return render(request, "feedback.html", {"form": form})

def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created.")
            return redirect("home")
    else:
        form = CustomUserCreationForm()
    return render(request, "register.html", {"form": form})
