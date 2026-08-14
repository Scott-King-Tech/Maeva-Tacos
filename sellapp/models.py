from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.
class User(AbstractUser):

    username = models.CharField(max_length=150, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    email = models.EmailField(blank=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.email})"

class Chef(User):

    class Meta:
        verbose_name = 'Chef'
        verbose_name_plural = 'Chefs'
    def __str__(self):
        return f"{self.username} ({self.email})"

class Tacos(models.Model):
    """
    Represents a taco item that can be ordered.
    """
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    tacospicture = models.ImageField(upload_to='tacos_pictures/', blank=True, null=True)
    
    class Meta:
        verbose_name = 'Taco'
        verbose_name_plural = 'Tacos'
    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('delivered', 'Delivered'),
    ]
    
    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    payment_method = models.CharField(max_length=20, default='cash')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
    
    def __str__(self):
        return f"Order #{self.id} - {self.customer_name}"
    
    @property
    def total(self):
        return sum(item.subtotal for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    taco = models.ForeignKey(Tacos, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    is_spicy = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'
    
    def __str__(self):
        return f"{self.quantity}x {self.taco.name}"
    
    @property
    def subtotal(self):
        return self.taco.price * self.quantity

# sellapp/models.py

# ... (tes modèles existants : User, Chef, Tacos, Order, OrderItem) ...

class Payment(models.Model):
    """
    Paiement pour une commande.
    """
    PAYMENT_METHODS = [
        ('cash', 'Cash on Delivery'),
        ('alipay', 'Alipay'),
    ]
    
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    order = models.OneToOneField(
        Order, 
        on_delete=models.CASCADE,
        related_name='payment'
    )
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    payment_method = models.CharField(
        max_length=20, 
        choices=PAYMENT_METHODS,
        default='cash'
    )
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending'
    )
    transaction_id = models.CharField(max_length=100, blank=True)
    alipay_trade_no = models.CharField(max_length=100, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
    
    def __str__(self):
        return f"Payment #{self.id} - Order #{self.order.id} - {self.get_status_display()}"