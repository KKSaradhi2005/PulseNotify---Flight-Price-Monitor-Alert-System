from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status

from .models import PriceAlert


class PulseNotifyTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='Test@12345'
        )

    def test_create_price_alert_authenticated(self):
        self.client.force_authenticate(
            user=self.user
        )

        response = self.client.post(
            '/api/alerts/',
            {
                'origin': 'DEL',
                'destination': 'BOM',
                'threshold_price': 5000
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            PriceAlert.objects.count(),
            1
        )

    def test_create_price_alert_without_authentication(self):

        response = self.client.post(
            '/api/alerts/',
            {
                'origin': 'DEL',
                'destination': 'BOM',
                'threshold_price': 5000
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_admin_summary_requires_admin(self):

        self.client.force_authenticate(
            user=self.user
        )

        response = self.client.get(
            '/api/admin/summary/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )