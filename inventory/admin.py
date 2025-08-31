from django.contrib import admin
from .models import EquipmentType, EquipmentItem, Checkout

@admin.register(EquipmentType)
class EquipmentTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(EquipmentItem)
class EquipmentItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'tamuk_inventory_number', 'equipment_type', 'status')
    list_filter = ('status', 'equipment_type', 'brand_manufacturer')
    search_fields = ('name', 'tamuk_inventory_number', 'serial_number', 'model')

@admin.register(Checkout)
class CheckoutAdmin(admin.ModelAdmin):
    list_display = ('equipment_item', 'user', 'status', 'request_date', 'due_date', 'checkout_date')
    list_filter = ('status', 'user')
    search_fields = ('equipment_item__name', 'user__username')
    ordering = ('status', '-request_date')