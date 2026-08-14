from django.contrib import admin
from .models import User, Chef, Tacos, Order, OrderItem
# Register your models here.
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'phone', 'address')
    search_fields = ('username', 'email', 'phone')

    

@admin.register(Chef)
class ChefAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'phone', 'address')
    search_fields = ('username', 'email', 'phone')



@admin.register(Tacos)
class TacosAdmin(admin.ModelAdmin):
    list_display = ('name', 'description','tacospicture', 'price')
    search_fields = ('name', 'description')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'phone', 'address', 'created_at')
    search_fields = ('customer_name', 'phone', 'address')
    list_filter = ('created_at',)

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'taco', 'quantity', 'is_spicy', 'notes')
    search_fields = ('order__customer_name', 'taco__name')