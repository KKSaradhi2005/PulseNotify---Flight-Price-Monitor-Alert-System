from celery import shared_task
import requests

from .models import PriceAlert, NotificationLog


@shared_task
def check_prices():

    active_alerts = PriceAlert.objects.filter(
        status='active'
    )

    routes = active_alerts.values_list(
        'origin',
        'destination'
    ).distinct()

    for origin, destination in routes:

        route = f'{origin}-{destination}'

        try:
            response = requests.get(
                'http://127.0.0.1:8000/api/flights/price/',
                params={
                    'route': route
                },
                timeout=10
            )
        except requests.RequestException:
            continue

        if response.status_code != 200:
            continue

        current_price = response.json().get('price')

        if current_price is None:
            continue

        route_alerts = active_alerts.filter(
            origin=origin,
            destination=destination
        )

        for alert in route_alerts:

            if current_price <= float(alert.threshold_price):
                alert.status = 'triggered'
                alert.save(update_fields=['status'])

                send_notification.delay(
                    str(alert.id),
                    current_price
                )

@shared_task
def send_notification(
    alert_id,
    triggered_price
):

    try:
        alert = PriceAlert.objects.get(
            id=alert_id
        )
    except PriceAlert.DoesNotExist:
        return

    message = (
        f'Price alert triggered! '
        f'{alert.origin}-{alert.destination} '
        f'is now ₹{triggered_price} - '
        f'below your threshold of '
        f'₹{alert.threshold_price}'
    )

    NotificationLog.objects.create(
        alert=alert,
        triggered_price=triggered_price,
        message=message
    )

    alert.status = 'triggered'
    alert.save()