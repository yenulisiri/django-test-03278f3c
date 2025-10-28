from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
from django.core.cache import cache
import json


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
        self.history_url = reverse('calculation_history')

    def test_post_addition(self):
        data = {'num1': 10.5, 'num2': 20.3, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 30.8)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(cache.get('current_result'), 30.8)

    def test_post_mixed_floats_and_zero(self):
        data = {'num1': -5.7, 'num2': 5.7, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(cache.get('current_result'), 0.0)

    def test_post_invalid_number_format(self):
        data = {'num1': 'abc', 'num2': 10.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid number format", response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_missing_parameter(self):
        data = {'num1': 5.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Missing parameters", response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_subtraction(self):
        data = {'num1': 10.5, 'num2': 3.2, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.3)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(cache.get('current_result'), 7.3)

    def test_post_subtraction_negative_numbers(self):
        data = {'num1': 2.5, 'num2': -5.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.5)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(cache.get('current_result'), 7.5)

    def test_post_multiplication(self):
        data = {'num1': 10.5, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 21.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(cache.get('current_result'), 21.0)

    def test_post_multiplication_negative_zero(self):
        data = {'num1': -5.0, 'num2': 0.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(cache.get('current_result'), 0.0)

    def test_post_division(self):
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(cache.get('current_result'), 5.0)

    def test_post_division_negative_numbers(self):
        data = {'num1': -7.5, 'num2': 2.5, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -3.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(cache.get('current_result'), -3.0)

    def test_post_division_by_zero(self):
        data = {'num1': 5.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Cannot divide by zero", response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_get_current_result(self):
        cache.set('current_result', 123.45)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 123.45)

    def test_delete_clear_calculator(self):
        cache.set('current_result', 99.99)
        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(cache.get('current_result'), 0.0)

    def test_get_calculation_history(self):
        Calculation.objects.create(num1=1.0, num2=2.0, operation='add', result=3.0)
        Calculation.objects.create(num1=4.0, num2=5.0, operation='multiply', result=20.0)
        response = self.client.get(self.history_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['result'], 20.0)  # Check most recent is first
        self.assertEqual(response.data[1]['result'], 3.0)

    def test_post_invalid_operation(self):
        data = {'num1': 5.0, 'num2': 3.0, 'operation': 'invalid_operation'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid operation", response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_get_initial_result(self):
        cache.delete('current_result')  # Ensure no result is in the cache
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 0.0)