"""tacosApp URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from sellapp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name='home'),
    path('menu/', views.menu, name='menu'),
    path('add-to-cart/<int:taco_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:taco_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update-cart/<int:taco_id>/', views.update_cart, name='update_cart'),
    path('clear-cart/', views.clear_cart, name='clear_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('admin/', admin.site.urls),
#   # Alipay payment URLs

    path('payment/alipay/<int:order_id>/', views.pay_with_alipay, name='pay_with_alipay'),
    path('payment/alipay/return/', views.alipay_return, name='alipay_return'),
    path('payment/alipay/notify/', views.alipay_notify, name='alipay_notify'),
    
    # Success page
    path('payment/success/<int:order_id>/', views.payment_success, name='payment_success'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

