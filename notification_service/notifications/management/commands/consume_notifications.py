import os
import time
import json
import requests

from django.core.management.base import BaseCommand
from notifications.models import Notification


class Command(BaseCommand):
    help = 'Consume RabbitMQ notifications using HTTP API'

    def handle(self, *args, **options):
        host = os.getenv('RABBITMQ_HOST', 'agriconnect-rabbitmq')
        auth = (
            os.getenv('RABBITMQ_USER', 'agriconnect'),
            os.getenv('RABBITMQ_PASSWORD', 'guest')
        )
        url = f'http://{host}:15672/api/queues/%2F/response_notifications/get'

        self.stdout.write('HTTP Consumer started')

        while True:
            try:
                r = requests.post(
                    url,
                    auth=auth,
                    json={
                        'count': 1,
                        'ackmode': 'ack_requeue_false',
                        'encoding': 'auto'
                    },
                    timeout=10
                )
                r.raise_for_status()

                for item in r.json():
                    data = item['payload']
                    if isinstance(data, str):
                        data = json.loads(data)

                    Notification.objects.create(
                        user_id=data['farmer_id'],
                        title='Nouvelle réponse à votre demande',
                        message=(
                            f"L'ingénieur a répondu à votre demande "
                            f"n°{data['demand_id']}. "
                            f"Réponse : {data.get('content', '')}"
                        ),
                        notification_type='response'
                    )
                    self.stdout.write('Notification created')

            except Exception as e:
                self.stderr.write(str(e))

            time.sleep(2)
