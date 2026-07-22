from django.contrib import admin
from .models import User, Chef, Tacos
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

