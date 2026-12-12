import os
import requests

CONSUL_URL = os.getenv(
    "CONSUL_HTTP_ADDR",
    "http://agriconnect-consul:8500"
)


def discover_service(service_name):
    url = f"{CONSUL_URL}/v1/health/service/{service_name}"

    try:
        response = requests.get(
            url,
            params={"passing": "true"},
            timeout=5
        )
        response.raise_for_status()

        services = response.json()

        if not services:
            raise Exception(
                f"No healthy instance found for {service_name}"
            )

        service = services[0]

        address = (
            service["Service"].get("Address")
            or service["Node"]["Address"]
        )

        port = service["Service"]["Port"]

        return f"http://{address}:{port}"

    except requests.RequestException as error:
        raise Exception(
            f"Could not contact Consul: {error}"
        )
