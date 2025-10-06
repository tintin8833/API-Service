from django.contrib import admin
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category', 'description')   # show category in list
    list_filter = ('category',)                                   # filter by category
    search_fields = ('name', 'description')                       # search bar
    fields = ('name', 'price', 'description', 'category', 'image', 'image2')
