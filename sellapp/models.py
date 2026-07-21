from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.
class User(AbstractUser):

    username = models.CharField(max_length=150, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.email})"

class Chef(User):

    def __str__(self):
        return f"{self.username} ({self.email})"

class Tacos(models.Model):
    """
    Represents a taco item that can be ordered.
    """
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    tacospicture = models.ImageField(upload_to='taco_pictures/', blank=True, null=True)
    
    def __str__(self):
        return self.name