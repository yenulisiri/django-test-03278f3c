from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_model_creation(self):
        calculation = Calculation.objects.create(
            num1=10.5,
            num2=20.3,
            operation='add',
            result=30.8
        )
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 20.3)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 30.8)
        self.assertIsNotNone(calculation.timestamp)

    def test_model_str_method(self):
        calculation = Calculation.objects.create(
            num1=5.0,
            num2=2.0,
            operation='multiply',
            result=10.0
        )
        expected_string = "5.0 multiply 2.0 = 10.0"
        self.assertEqual(str(calculation), expected_string)