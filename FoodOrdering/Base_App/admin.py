from django.contrib import admin
from django.utils.html import format_html 
from .models import Category, MenuItem, Cart, CartItem, Order, OrderItem, Feedback

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "category", "price", "image_tag")
    list_filter = ("category",)
    search_fields = ("name",)
    fields = ("name", "category", "description", "price", "image")  # ensures no nested lists

    def image_tag(self, obj):
        # Safe display: use placeholder if no image
        if obj.image and hasattr(obj.image, 'url'):
            url = obj.image.url
        else:
            url = "/media/menu_images/placeholder.png"  # make sure this file exists
        return format_html('<img src="{}" style="width:50px;height:50px;" />', url)
    image_tag.short_description = "Image"
class CartItemInline(admin.TabularInline):
    model = CartItem
    readonly_fields = ("menu_item", "quantity")

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at")
    inlines = [CartItemInline]

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ("menu_item", "quantity")

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total_price", "status", "created_at")
    list_filter = ("status",)
    inlines = [OrderItemInline]
    actions = [
        "mark_pending",
        "mark_confirmed",
        "mark_out_for_delivery",
        "mark_delivered",
        "mark_cancelled",
    ]
    def display_items(self, obj):
        return ", ".join([f"{item.menu_item.name} (x{item.quantity})" for item in obj.order_items.all()])
    display_items.short_description = "Order Items"


    def mark_pending(self, request, queryset):
        queryset.update(status="Pending")
    mark_pending.short_description = "Mark selected orders as Pending"

    def mark_confirmed(self, request, queryset):
        queryset.update(status="Confirmed")
    mark_confirmed.short_description = "Mark selected orders as Confirmed"

    def mark_out_for_delivery(self, request, queryset):
        queryset.update(status="Out for Delivery")
    mark_out_for_delivery.short_description = "Mark selected orders as Out for Delivery"

    def mark_delivered(self, request, queryset):
        queryset.update(status="Delivered")
    mark_delivered.short_description = "Mark selected orders as Delivered"

    def mark_cancelled(self, request, queryset):
        queryset.update(status="Cancelled")
    mark_cancelled.short_description = "Mark selected orders as Cancelled"
@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("user", "rating", "created_at")
    search_fields = ("user__username", "message")


