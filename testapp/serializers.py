from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = '__all__'
        read_only_fields = ['result', 'operation']

    def validate(self, data):
        """
        Check that num2 is not zero for division.
        """
        if self.initial_data.get('operation') == 'divide' and data['num2'] == 0:
            raise serializers.ValidationError("Cannot divide by zero.")
        return data