from django.shortcuts import render
from .models import Tacos


# Create your views here.

def index(request):
    return render(request, 'sellapp/index.html')

def menu(request):
    tacos = Tacos.objects.all()
    return render(request, 'sellapp/index.html', {'tacos': tacos})