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