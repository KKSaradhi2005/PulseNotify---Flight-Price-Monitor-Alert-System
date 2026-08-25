from random import randint

from django.contrib.auth.models import User
from django.http import JsonResponse

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import NotificationLog, PriceAlert
from .serializers import (
    PriceAlertSerializer,
    RegisterSerializer,)
from django.db.models import Count
from .permissions import IsAdminUser

MOCK_PRICES = {
    'DEL-BOM': (3500, 8000),
    'BLR-HYD': (2500, 6000),
    'DEL-BLR': (4000, 9000),
    'BOM-GOA': (2000, 5000),
}

class RegisterView(APIView):
    def post(self, request):

        serializer = RegisterSerializer(
            data=request.data
        )

        if serializer.is_valid():

            user = serializer.save()

            return Response(
                {
                    'message': 'User registered successfully',
                    'user_id': user.id,
                    'username': user.username,
                    'email': user.email,
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
class LoginView(APIView):

    def post(self, request):

        username = request.data.get('username')
        password = request.data.get('password')

        user = User.objects.filter(
            username=username
        ).first()

        if user is None:
            return Response(
                {
                    'detail': 'Invalid username or password'
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.check_password(password):
            return Response(
                {
                    'detail': 'Invalid username or password'
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            status=status.HTTP_200_OK
        )
class PriceAlertListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        alerts = request.user.alerts.all()

        serializer = PriceAlertSerializer(
            alerts,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def post(self, request):

        serializer = PriceAlertSerializer(
            data=request.data
        )

        if serializer.is_valid():

            alert = serializer.save(
                user=request.user
            )

            return Response(
                PriceAlertSerializer(alert).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
class PriceAlertDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):

        try:
            alert = request.user.alerts.get(
                pk=pk
            )
        except PriceAlert.DoesNotExist:
            return Response(
                {
                    'detail': 'Alert not found.'
                },
                status=status.HTTP_404_NOT_FOUND
            )

        alert.status = 'inactive'
        alert.save(update_fields=['status'])

        return Response(
            {
                'id': str(alert.id),
                'origin': alert.origin,
                'destination': alert.destination,
                'threshold_price': str(alert.threshold_price),
                'status': alert.status,
            },
            status=status.HTTP_200_OK
        )
def get_flight_price(request):

    route = request.GET.get('route', '')

    price_range = MOCK_PRICES.get(route)

    if not price_range:
        return JsonResponse(
            {
                'error': 'Route not found'
            },
            status=404
        )

    price = randint(*price_range)

    return JsonResponse(
        {
            'route': route,
            'price': price
        },
        status=200
    )
class AdminSummaryView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsAdminUser,
    ]

    def get(self, request):

        total_alerts = PriceAlert.objects.count()

        active_alerts = PriceAlert.objects.filter(
            status='active'
        ).count()

        triggered_alerts = PriceAlert.objects.filter(
            status='triggered'
        ).count()

        total_notifications = NotificationLog.objects.count()

        top_routes = (
            PriceAlert.objects
            .values(
                'origin',
                'destination'
            )
            .annotate(
                alert_count=Count('id')
            )
            .order_by('-alert_count')[:5]
        )

        return Response(
            {
                'total_alerts': total_alerts,
                'active_alerts': active_alerts,
                'triggered_alerts': triggered_alerts,
                'total_notifications': total_notifications,
                'top_routes': list(top_routes),
            },
            status=status.HTTP_200_OK
        )