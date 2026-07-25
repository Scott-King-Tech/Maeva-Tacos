from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import Tacos, Order, OrderItem

# Create your views here.

def index(request):
    return render(request, 'sellapp/index.html')

'''def menu(request):
    tacos = Tacos.objects.all()
    return render(request, 'sellapp/index.html', {'tacos': tacos})'''

def menu(request):
    """Page menu avec le panier dans l'aside."""
    tacos = Tacos.objects.all()
    
    # Récupérer le panier de la session
    cart = request.session.get('cart', {})
    cart_items = []
    cart_total = 0
    
    for item_key, item_data in cart.items():
        taco = get_object_or_404(Tacos, id=item_data['taco_id'])
        subtotal = taco.price * item_data['quantity']
        cart_total += subtotal
        cart_items.append({
            'key': item_key,
            'taco': taco,
            'quantity': item_data['quantity'],
            'is_spicy': item_data.get('is_spicy', False),
            'notes': item_data.get('notes', ''),
            'subtotal': subtotal,
        })
    
    return render(request, 'sellapp/index.html', {
        'tacos': tacos,
        'cart_items': cart_items,
        'cart_total': cart_total,
        'cart_count': sum(item['quantity'] for item in cart.values()),
        
    })

