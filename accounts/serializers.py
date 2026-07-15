from rest_framework import serializers


class SignUpSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)


class SignInSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)


class ProfileSerializer(serializers.Serializer):
    fullName = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
    )
    email = serializers.EmailField(
        required=False,
        allow_blank=True,
    )
    phone = serializers.CharField(
        max_length=30,
        required=False,
        allow_blank=True,
        allow_null=True,
    )

    def to_representation(self, profile):
        user = profile.user

        avatar = None

        if profile.avatar:
            avatar = {
                "src": profile.avatar.url,
                "alt": user.get_full_name() or user.username,
            }

        return {
            "fullName": user.get_full_name() or user.username,
            "email": user.email or "",
            "phone": profile.phone or "",
            "avatar": avatar,
        }


class PasswordChangeSerializer(serializers.Serializer):
    currentPassword = serializers.CharField(write_only=True)
    newPassword = serializers.CharField(write_only=True)
