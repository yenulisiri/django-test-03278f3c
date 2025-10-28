from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add',  # Initial operation, will be overwritten
            'result': 15.0  # Initial result, will be overwritten
        }

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data={'num1': 7.0, 'num2': 3.0})
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 7.0)
        self.assertEqual(calculation.num2, 3.0)

    def test_serializer_invalid_data_divide_by_zero(self):
        serializer = CalculationSerializer(data={'num1': 10.0, 'num2': 0.0})
        serializer.initial_data = {'operation': 'divide'} # Simulate operation from the view
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Cannot divide by zero.")

    def test_serializer_read_only_fields(self):
        serializer = CalculationSerializer(data={'num1': 7.0, 'num2': 3.0, 'result': 100.0, 'operation': 'invalid'})
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertNotEqual(calculation.result, 100.0) # Should be automatically computed in view
        self.assertNotEqual(calculation.operation, 'invalid') # Should be set by the view
    
    def test_serializer_validation_num2_required(self):
        serializer = CalculationSerializer(data={'num1': 10.0})
        self.assertFalse(serializer.is_valid())
        self.assertIn('num2', serializer.errors)

    def test_serializer_validation_num1_required(self):
        serializer = CalculationSerializer(data={'num2': 10.0})
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)