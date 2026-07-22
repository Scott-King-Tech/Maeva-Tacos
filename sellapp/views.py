from django.shortcuts import render


# Create your views here.

def index(request):
    return render(request, 'sellapp/index.html')

def menu(request):
    tacos = Tacos.objects.all()
    return render(request, 'sellapp/menu.html', {'tacos': tacos})