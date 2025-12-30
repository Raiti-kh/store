from rest_framework import serializers


class UserSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=255, unique=True, required=True)
    phone_number = serializers.PhoneNumberField(unique=True, region='IR', required=True)
    username = serializers.CharField(max_length=100, required=True)
    age = serializers.IntegerField(default=0, required=True)
