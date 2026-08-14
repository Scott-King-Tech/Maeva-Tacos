# sellapp/utils.py

from alipay import AliPay
from django.conf import settings


def get_alipay_client():
    """
    Crée le client Alipay pour faire les paiements.
    """
    return AliPay(
        appid=settings.ALIPAY_APP_ID,
        app_notify_url=settings.ALIPAY_NOTIFY_URL,
        app_private_key_string=settings.ALIPAY_PRIVATE_KEY,
        alipay_public_key_string=settings.ALIPAY_PUBLIC_KEY,
        sign_type="RSA2",
        debug=settings.ALIPAY_SANDBOX
    )


def create_alipay_payment(order, payment):
    """
    Crée un lien de paiement Alipay.
    """
    alipay = get_alipay_client()
    
    # Numéro unique pour cette transaction
    out_trade_no = f"TACO{order.id}"
    
    # Crée la commande de paiement
    order_string = alipay.api_alipay_trade_page_pay(
        out_trade_no=out_trade_no,
        total_amount=str(payment.amount),  # Le montant à payer
        subject=f"Maeva Tacos - Order #{order.id}",
        return_url=settings.ALIPAY_RETURN_URL,
        notify_url=settings.ALIPAY_NOTIFY_URL,
    )
    
    # URL de paiement (sandbox pour test)
    if settings.ALIPAY_SANDBOX:
        pay_url = f"https://openapi-sandbox.dl.alipaydev.com/gateway.do?{order_string}"
    else:
        pay_url = f"https://openapi.alipay.com/gateway.do?{order_string}"
    
    return pay_url, out_trade_no