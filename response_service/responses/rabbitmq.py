
import os
import json
import pika


def publish_response_notification(data):
    credentials = pika.PlainCredentials(
        os.getenv('RABBITMQ_USER', 'guest'),
        os.getenv('RABBITMQ_PASSWORD', 'guest')
    )

    parameters = pika.ConnectionParameters(
        host=os.getenv('RABBITMQ_HOST', 'localhost'),
        port=int(os.getenv('RABBITMQ_PORT', '5672')),
        credentials=credentials,
        heartbeat=60,
        blocked_connection_timeout=30
    )

    connection = pika.BlockingConnection(parameters)

    try:
        channel = connection.channel()

        channel.queue_declare(
            queue='response_notifications',
            durable=True
        )

        channel.basic_publish(
            exchange='',
            routing_key='response_notifications',
            body=json.dumps(data),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type='application/json'
            )
        )
    finally:
        connection.close()
