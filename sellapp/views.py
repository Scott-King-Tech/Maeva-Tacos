from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import Tacos, Order, OrderItem,Payment
from django.contrib import messages
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .utils import get_alipay_client, create_alipay_payment

# Create your views here.

def index(request):
    return render(request, 'sellapp/home.html')


def get_cart_from_session(request):
    """Return the cart stored in the session."""
    return request.session.get('cart', {})


def get_cart_display_data(request):
    """Build the data used to render the cart and checkout summary."""
    cart = get_cart_from_session(request)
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

    return {
        'cart_items': cart_items,
        'cart_total': total,
        'sub_total': total,
        'cart_count': sum(item['quantity'] for item in cart.values()),
    }


def menu(request):
    """Page menu avec le panier dans l'aside."""
    query = request.GET.get('q', '').strip()

    if query:
        tacos = Tacos.objects.filter(name__icontains=query)
    else:
        tacos = Tacos.objects.all()

    cart_data = get_cart_display_data(request)

    return render(request, 'sellapp/index.html', {
        'tacos': tacos,
        'query': query,
        **cart_data,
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

def checkout(request):
    """
    Formulaire client + confirmation de commande.
    Le panier est déjà rempli (sur la page menu).
    """
    cart_data = get_cart_display_data(request)
    
    if not cart_data['cart_items']:
        messages.warning(request, 'Your cart is empty!')
        return redirect('menu')
    
    if request.method == 'POST':
        # Récupérer les infos du formulaire
        customer_name = request.POST.get('customer_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address', '')
        payment_method = request.POST.get('payment_method', 'cash')
        
        # Créer la commande
        order = Order.objects.create(
            customer_name=customer_name,
            phone=phone,
            address=address,
            payment_method=payment_method,
        )
        
        # Copier les items du panier vers OrderItem
        cart = get_cart_from_session(request)
        for key, data in cart.items():
            try:
                taco = Tacos.objects.get(id=data['taco_id'])
                OrderItem.objects.create(
                    order=order,
                    taco=taco,
                    quantity=data['quantity'],
                    is_spicy=data.get('is_spicy', False),
                    notes=data.get('notes', ''),
                )
            except Tacos.DoesNotExist:
                continue
        
        # Vider le panier
        request.session['cart'] = {}
        request.session.modified = True

        if payment_method == 'cash':
            messages.success(request, f'Order #{order.id} placed successfully!')
            return redirect('order_confirmation', order_id=order.id)

        if payment_method == 'alipay':
            return redirect('pay_with_alipay', order_id=order.id)
    
    return render(request, 'sellapp/checkout.html', cart_data)


def order_confirmation(request, order_id):
    """Page de confirmation."""
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'sellapp/order_confirmation.html', {
        'order': order,
    })


#alipay integration views



def pay_with_alipay(request, order_id):
    """
    Vue qui redirige le client vers Alipay pour payer.
    """
    # Récupère la commande
    order = get_object_or_404(Order, id=order_id)
    
    # Crée ou récupère le paiement
    payment, created = Payment.objects.get_or_create(
        order=order,
        defaults={
            'amount': order.total,
            'payment_method': 'alipay',
        }
    )
    
    # Crée le lien de paiement Alipay
    pay_url, trade_no = create_alipay_payment(order, payment)
    
    # Sauvegarde le numéro de transaction
    payment.transaction_id = trade_no
    payment.save()
    
    # Redirige vers Alipay
    return redirect(pay_url)


def alipay_return(request):
    """
    Le client revient ici après avoir payé sur Alipay.
    """
    # Récupère les paramètres d'Alipay
    params = request.GET.dict()
    
    if not params:
        messages.error(request, 'Payment cancelled.')
        return redirect('menu')
    
    # Vérifie la signature (sécurité)
    alipay = get_alipay_client()
    
    if alipay.verify(params, params.get('sign')):
        # Paiement réussi !
        trade_no = params.get('out_trade_no')
        
        try:
            payment = Payment.objects.get(transaction_id=trade_no)
            payment.status = 'completed'
            payment.paid_at = timezone.now()
            payment.save()
            
            # Marque la commande comme payée
            payment.order.is_paid = True
            payment.order.status = 'paid'
            payment.order.save()
            
            # Vide le panier
            request.session['cart'] = {}
            request.session.modified = True
            
            messages.success(request, 'Payment successful! 🎉')
            return redirect('payment_success', order_id=payment.order.id)
            
        except Payment.DoesNotExist:
            messages.error(request, 'Payment not found.')
            return redirect('menu')
    else:
        messages.error(request, 'Payment verification failed.')
        return redirect('menu')


@csrf_exempt
def alipay_notify(request):
    """
    Alipay envoie une notification ici quand le paiement est fait.
    C'est plus fiable que le return_url.
    """
    if request.method != 'POST':
        return HttpResponse('fail')
    
    # Récupère les données
    params = request.POST.dict()
    
    # Vérifie la signature
    alipay = get_alipay_client()
    
    if alipay.verify(params, params.get('sign')):
        trade_no = params.get('out_trade_no')
        trade_status = params.get('trade_status')
        
        # Vérifie le statut
        if trade_status in ('TRADE_SUCCESS', 'TRADE_FINISHED'):
            try:
                payment = Payment.objects.get(transaction_id=trade_no)
                payment.status = 'completed'
                payment.paid_at = timezone.now()
                payment.save()
                
                payment.order.is_paid = True
                payment.order.status = 'paid'
                payment.order.save()
                
                return HttpResponse('success')
                
            except Payment.DoesNotExist:
                pass
    
    return HttpResponse('fail')
# sellapp/views.py

# ... (tes autres vues) ...

def payment_success(request, order_id):
    """
    Page affichée après un paiement réussi.
    """
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'sellapp/payment_success.html', {
        'order': order,
    })
    
def order_confirmation(request, order_id):
    """
    Page de confirmation de commande (sans paiement).
    """
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'sellapp/order_confirmation.html', {
        'order': order,
    })
