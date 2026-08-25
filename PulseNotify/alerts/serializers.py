from django.contrib.auth.models import User
from rest_framework import serializers

from .models import PriceAlert


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
        ]

    def create(self, validated_data):

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )

        return user


class PriceAlertSerializer(serializers.ModelSerializer):

    class Meta:
        model = PriceAlert
        fields = [
            'id',
            'origin',
            'destination',
            'threshold_price',
            'status',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'status',
            'created_at',
        ]

    def validate_origin(self, value):

        value = value.strip().upper()

        if len(value) != 3:
            raise serializers.ValidationError(
                'Origin must be a 3-letter airport code.'
            )

        return value

    def validate_destination(self, value):

        value = value.strip().upper()

        if len(value) != 3:
            raise serializers.ValidationError(
                'Destination must be a 3-letter airport code.'
            )

        return value

    def validate_threshold_price(self, value):

        if value <= 0:
            raise serializers.ValidationError(
                'Threshold price must be greater than zero.'
            )

        return value