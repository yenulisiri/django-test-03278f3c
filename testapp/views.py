from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
from django.core.cache import cache

class CalculatorAPIView(APIView):
    
    def post(self, request):
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')
        operation = request.data.get('operation')

        if not all([num1, num2, operation]):
            return Response({"error": "Missing parameters"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({"error": "Invalid number format"}, status=status.HTTP_400_BAD_REQUEST)

        if operation not in ['add', 'subtract', 'multiply', 'divide']:
             return Response({"error": "Invalid operation"}, status=status.HTTP_400_BAD_REQUEST)

        if operation == 'divide' and num2 == 0:
            return Response({"error": "Cannot divide by zero"}, status=status.HTTP_400_BAD_REQUEST)

        if operation == 'add':
            result = num1 + num2
        elif operation == 'subtract':
            result = num1 - num2
        elif operation == 'multiply':
            result = num1 * num2
        else:
            result = num1 / num2

        calculation_data = {'num1': num1, 'num2': num2, 'operation': operation, 'result': result}
        serializer = CalculationSerializer(data=calculation_data)

        if serializer.is_valid():
            serializer.save()
            cache.set('current_result', result) # Store the result in cache
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        Retrieve the current result.
        """
        current_result = cache.get('current_result', 0.0)
        return Response({'current_result': current_result}, status=status.HTTP_200_OK)

    def delete(self, request):
        """
        Clear the current result (reset to 0.0).
        """
        cache.set('current_result', 0.0)
        return Response({'message': 'Calculator cleared'}, status=status.HTTP_204_NO_CONTENT)

class CalculationHistoryAPIView(APIView):
    """
    Retrieve calculation history.
    """
    def get(self, request):
        calculations = Calculation.objects.all().order_by('-timestamp')
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)