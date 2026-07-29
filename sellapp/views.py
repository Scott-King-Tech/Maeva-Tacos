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
    total = 0
    
    for item_key, item_data in cart.items():
        taco = get_object_or_404(Tacos, id=item_data['taco_id'])
        subtotal = taco.price * item_data['quantity']
        total += subtotal
        cart_items.append({
            'taco': taco,
            'quantity': item_data['quantity'],
            'is_spicy': item_data.get('is_spicy', False),
            'notes': item_data.get('notes', ''),
            'subtotal': subtotal,
        })
    
    return render(request, 'sellapp/index.html', {
        'tacos': tacos,
        'cart_items': cart_items,
        'cart_total': total,
        'sub_total': total,
        'cart_count': sum(item['quantity'] for item in cart.values()),
    })


def add_to_cart(request, taco_id):
    """Ajouter un taco au panier (session)."""
    if request.method == 'POST':
        taco = get_object_or_404(Tacos, id=taco_id)
        
        # Récupérer ou créer le panier
        cart = request.session.get('cart', {})
        
        # Données du formulaire
        quantity = int(request.POST.get('quantity', 1))
        is_spicy = request.POST.get('is_spicy') == 'on'
        notes = request.POST.get('notes', '')

        item_key = str(taco_id)
        
        if item_key in cart :
            #item already in cart, update quantity

            cart[item_key]['quantity'] += quantity
        else:
            #new item in cart
            cart[item_key] = {
                'taco_id': taco.id,
                'quantity': quantity,
                'is_spicy': is_spicy,
                'notes': notes,
            }

        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, f"{taco.name} added to cart.")
        return redirect('menu')
    return redirect('menu')

def remove_from_cart(request, taco_id):
    """Remove a taco from the cart (session)."""
    cart = request.session.get('cart', {})
    item_key = str(taco_id)
    
    if item_key in cart:
        del cart[item_key]
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, "Item removed from cart.")
    else:
        messages.error(request, "Item not found in cart.")
    
    return redirect('menu')

def update_cart(request, taco_id):
    """Update the quantity of a taco in the cart (session)."""
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        item_key = str(taco_id)
        
        if item_key in cart:
            quantity = cart[item_key]['quantity']
            action = request.POST.get('action')
            if action == 'increase':
                quantity += 1
            elif action == 'decrease':
                quantity = max(cart[item_key]['quantity'] - 1, 0)
            else:
                try:
                    quantity = int(request.POST.get('quantity', quantity))
                except ValueError:
                    quantity = cart[item_key]['quantity']

            if quantity > 0:
                cart[item_key]['quantity'] = quantity
                messages.success(request, "Cart updated.")
            else:
                del cart[item_key]
                messages.success(request, "Item removed from cart.")
            
            request.session['cart'] = cart
            request.session.modified = True
        else:
            messages.error(request, "Item not found in cart.")
    
    return redirect('menu')

def clear_cart(request):
    """Clear the entire cart (session)."""
    request.session['cart'] = {}
    request.session.modified = True
    messages.success(request, "Cart cleared.")
    return redirect('menu')