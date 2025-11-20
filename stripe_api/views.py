import os

import stripe
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from dotenv import load_dotenv

from .models import Item

load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


def item_detail(request, id):
    item = get_object_or_404(Item, id=id)
    return render(
        request,
        "stripe_api/item_detail.html",
        {
            "item": item,
            "STRIPE_PUBLIC_KEY": os.getenv("STRIPE_PUBLIC_KEY"),
        },
    )


def create_checkout_session(request, id):
    item = get_object_or_404(Item, id=id)

    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": item.name,
                            "description": item.description,
                        },
                        "unit_amount": item.price,
                    },
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url=request.build_absolute_uri("/success/"),
            cancel_url=request.build_absolute_uri("/cancel/"),
        )

        return JsonResponse({"id": checkout_session.id})
    except Exception as e:
        return JsonResponse({"error": str(e)})


def success(request):
    return render(request, "stripe_api/success.html")


def cancel(request):
    return render(request, "stripe_api/cancel.html")
