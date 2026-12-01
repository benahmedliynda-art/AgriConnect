
from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status

from .models import Farmer, Engineer, Farm, Specialty


class ProfileServiceTests(APITestCase):

    def setUp(self):
        self.farmer = Farmer.objects.create(
            full_name="Ahmed Benali",
            phone="0550123456",
            address="Blida"
        )

        self.engineer = Engineer.objects.create(
            full_name="Yacine Amrani",
            phone="0661234533",
            address="Boumerdes"
        )

        self.specialty = Specialty.objects.create(
            engineer=self.engineer,
            name="Irrigation",
            description="Water management"
        )

        self.farm = Farm.objects.create(
            farmer=self.farmer,
            name="Green Farm",
            location="Blida",
            area=5.5
        )

    def test_get_farmers(self):
        response = self.client.get('/api/farmers/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_engineers(self):
        response = self.client.get('/api/engineers/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_farms(self):
        response = self.client.get('/api/farms/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_specialties(self):
        response = self.client.get('/api/specialties/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search_engineer_by_specialty(self):
        response = self.client.get(
            '/api/engineers/?search=Irrigation'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_engineer_by_specialty(self):
        response = self.client.get(
            '/api/engineers/?specialty=Irrigation'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_engineer_has_specialty(self):
        response = self.client.get('/api/engineers/')
        self.assertEqual(
            response.data[0]['specialties'][0]['name'],
            'Irrigation'
        )

    def test_farmer_has_farm(self):
        self.assertEqual(self.farmer.farms.count(), 1)

