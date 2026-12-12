
import os
import requests


def publish_response_notification(data):
    user = os.getenv('RABBITMQ_USER', 'guest')
    password = os.getenv('RABBITMQ_PASSWORD', 'guest')

    url = 'http://agriconnect-rabbitmq:15672/api/exchanges/%2F/amq.default/publish'

    payload = {
        'properties': {
            'delivery_mode': 2,
            'content_type': 'application/json'
        },
        'routing_key': 'response_notifications',
        'payload': __import__('json').dumps(data),
        'payload_encoding': 'string'
    }

    response = requests.post(
        url,
        auth=(user, password),
        json=payload,
        timeout=5
    )
    response.raise_for_status()

    if not response.json().get('routed'):
        raise Exception('RabbitMQ message was not routed')
