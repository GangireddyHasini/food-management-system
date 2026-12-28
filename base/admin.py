from django.contrib import admin
from .models import Order, OrderItem, Category, Food

# 🍽 Inline Order Items in the Order Page
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


# ✅ Order Admin
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'user_email', 'phone', 'status', 'created_at']
    list_editable = ['status']
    search_fields = ['full_name', 'user__email', 'id']
    list_filter = ['payment_method', 'status', 'created_at']
    inlines = [OrderItemInline]
    readonly_fields = ('created_at',)

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'


# ✅ Category Admin
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']


# ✅ Food Admin
@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'short_description']
    search_fields = ['name', 'category__name']
    list_filter = ['category']
    list_editable = ['price']
    readonly_fields = ['image_preview']
    fields = ('name', 'category', 'description', 'price', 'image', 'image_preview')

    def short_description(self, obj):
        return obj.description[:50] + ('...' if len(obj.description) > 50 else '')
    short_description.short_description = 'Description'

    def image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" width="100" height="100" style="border-radius:8px;" />'
        return "No Image"
    image_preview.allow_tags = True
    image_preview.short_description = 'Preview'


# ✅ Order Item Admin
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'food', 'quantity', 'price']
    search_fields = ['order__id', 'food__name']
    list_filter = ['food']
