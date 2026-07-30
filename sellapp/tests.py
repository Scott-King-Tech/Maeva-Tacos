from django.test import TestCase
from django.urls import reverse
from .models import Order, OrderItem, Tacos


class CheckoutFlowTests(TestCase):
    def setUp(self):
        self.taco = Tacos.objects.create(
            name='Chicken Taco',
            description='Spicy chicken taco',
            price=5.50,
        )

    def test_checkout_creates_order_and_redirects_to_confirmation(self):
        session = self.client.session
        session['cart'] = {
            '1': {
                'taco_id': self.taco.id,
                'quantity': 2,
                'is_spicy': True,
                'notes': 'extra salsa',
            }
        }
        session.save()

        response = self.client.post(reverse('checkout'), {
            'customer_name': 'Alice',
            'phone': '0123456789',
            'address': 'Paris',
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Order.objects.filter(customer_name='Alice').exists())

        order = Order.objects.get(customer_name='Alice')
        self.assertEqual(order.phone, '0123456789')
        self.assertEqual(order.address, 'Paris')
        self.assertTrue(OrderItem.objects.filter(order=order, taco=self.taco).exists())

        self.assertEqual(self.client.session.get('cart', {}), {})

        confirmation_response = self.client.get(reverse('order_confirmation', args=[order.id]))
        self.assertContains(confirmation_response, 'Order')
        self.assertContains(confirmation_response, 'Alice')
