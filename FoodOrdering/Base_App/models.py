from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Category(models.Model):
    name= models.CharField(max_length=100,unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    def __str__(self):
        return self.name
class MenuItem(models.Model):
    category= models.ForeignKey(Category, on_delete=models.CASCADE, related_name="items")
    name= models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=7,decimal_places=2)
    image = models.ImageField(upload_to="menu_images/",blank=True, null=True, default="menu_images/placeholder.png")
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name
class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="cart")
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return sum(ci.subtotal()  for ci in self.items.all())
    def __str__(self):
        return f"Cart({self.user.username})"
class CartItem(models.Model):
    cart= models.ForeignKey(Cart, on_delete= models.CASCADE,related_name="items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.menu_item.price* self.quantity
    def __str__(self):
        return f"{self.quantity} x {self.menu_item.name}"


ORDER_STATUS = [
    ("Pending", "Pending"),
    ("Confirmed", "Confirmed"),
    ("Out for Delivery", "Out for Delivery"),
    ("Delivered", "Delivered"),
    ("Cancelled", "Cancelled"),
]
class Order(models.Model):
    user= models.ForeignKey(User,on_delete=models.CASCADE, related_name="orders")
    items= models.ManyToManyField(MenuItem, through="OrderItem")
    total_price = models.DecimalField(max_digits=9, decimal_places=2)
    status= models.CharField(max_length=30,choices= ORDER_STATUS,default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return f"Order {self.id}({self.user.username})"

class OrderItem(models.Model):
    order=models.ForeignKey(Order, on_delete=models.CASCADE, related_name="order_items")
    menu_item= models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.menu_item.price * self.quantity



class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete= models.SET_NULL, null=True, blank= True)
    message = models.TextField()
    rating = models.IntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback by {self.user or 'Anonymous'} ({self.rating})"
    
