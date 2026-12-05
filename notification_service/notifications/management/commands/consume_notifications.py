
import os
import json
import pika

from django.core.management.base import BaseCommand
from notifications.models import Notification


class Command(BaseCommand):
    help = 'Listen to RabbitMQ and create notifications'

    def handle(self, *args, **options):

        credentials = pika.PlainCredentials(
            os.getenv('RABBITMQ_USER', 'guest'),
            os.getenv('RABBITMQ_PASSWORD', 'guest')
        )

        parameters = pika.ConnectionParameters(
            host=os.getenv('RABBITMQ_HOST', 'localhost'),
            port=int(os.getenv('RABBITMQ_PORT', '5672')),
            credentials=credentials,
            heartbeat=60
        )

        self.stdout.write('Connecting to RabbitMQ...')

        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()

        channel.queue_declare(
            queue='response_notifications',
            durable=True
        )

        channel.basic_qos(prefetch_count=1)

        def callback(ch, method, properties, body):
            try:
                data = json.loads(body.decode('utf-8'))

                farmer_id = data['farmer_id']
                response_id = data['response_id']
                demand_id = data['demand_id']

                notification = Notification.objects.create(
                    user_id=farmer_id,
                    title='Nouvelle réponse à votre demande',
                    message=(
                        f"L'ingénieur a répondu à votre demande "
                        f"n°{demand_id}. "
                        f"Réponse : {data.get('content', '')}"
                    ),
                    notification_type='response'
                )

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Notification {notification.id} created '
                        f'for farmer {farmer_id} '
                        f'(response {response_id})'
                    )
                )

                ch.basic_ack(delivery_tag=method.delivery_tag)

            except Exception as error:
                self.stderr.write(
                    self.style.ERROR(f'Processing error: {error}')
                )

                ch.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=True
                )

        channel.basic_consume(
            queue='response_notifications',
            on_message_callback=callback
        )

        self.stdout.write(
            self.style.SUCCESS(
                'Consumer started. Waiting for notifications...'
            )
        )

        try:
            channel.start_consuming()
        except KeyboardInterrupt:
            self.stdout.write('Stopping consumer...')
            channel.stop_consuming()
        finally:
            if connection.is_open:
                connection.close()
