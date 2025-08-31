from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class EquipmentType(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text="e.g., Drone, GPS, Camera")
    def __str__(self):
        return self.name
    class Meta:
        verbose_name_plural = "Equipment Types"

class EquipmentItem(models.Model):
    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Reserved', 'Reserved'),
        ('Checked Out', 'Checked Out'),
        ('In Repair', 'In Repair'),
    ]

    name = models.CharField(max_length=200, help_text="A descriptive name, e.g., DJI Mavic 3 Pro #1")
    equipment_type = models.ForeignKey(EquipmentType, on_delete=models.PROTECT, verbose_name="Instrument Type")
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Available')
    brand_manufacturer = models.CharField(max_length=100, blank=True)
    model = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, unique=True, blank=True, null=True,
                                     verbose_name="Manufacturer Serial")
    tamuk_inventory_number = models.CharField(max_length=50, unique=True, verbose_name="TAMUK Inventory Number")
    purchase_date = models.DateField(blank=True, null=True)
    storage_room = models.CharField(max_length=100, blank=True)
    storage_cabinet_shelf = models.CharField(max_length=100, blank=True, verbose_name="Storage Cabinet/Shelf")
    faa_registration_number = models.CharField(max_length=100, blank=True, verbose_name="FAA Registration Number")

    def __str__(self):
        return f"{self.name} ({self.tamuk_inventory_number})"


class Checkout(models.Model):
    STATUS_CHOICES = [
        ('REQUESTED', 'Requested'),
        ('CHECKED_OUT', 'Checked Out'),
    ]

    equipment_item = models.ForeignKey(EquipmentItem, on_delete=models.CASCADE, related_name='checkouts')
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='checkouts',
                             help_text="The person requesting the item")
    request_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    notes = models.TextField(blank=True, help_text="Reason for checkout, project name, etc.")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='REQUESTED')
    approved_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='approved_checkouts', null=True,
                                    blank=True)
    checkout_date = models.DateTimeField(null=True, blank=True, help_text="Set automatically on approval")
    checkin_date = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.equipment_item.name} requested by {self.user.username}"

    @property
    def is_overdue(self):
        return self.status == 'CHECKED_OUT' and self.checkin_date is None and self.due_date < timezone.now()
