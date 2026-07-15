from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.templatetags.static import static
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from orders.models import Order

from .models import Profile
from .serializers import (
    PasswordChangeSerializer,
    ProfileSerializer,
    SignInSerializer,
    SignUpSerializer,
)


def get_user_profile(user):
    profile, created = Profile.objects.get_or_create(user=user)
    return profile


def set_user_full_name(user, full_name):
    parts = full_name.strip().split(maxsplit=1)

    user.first_name = parts[0] if parts else ""
    user.last_name = parts[1] if len(parts) > 1 else ""

    user.save()


@api_view(["POST"])
def sign_up(request):
    serializer = SignUpSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    name = serializer.validated_data["name"]
    username = serializer.validated_data["username"]
    password = serializer.validated_data["password"]

    if User.objects.filter(username=username).exists():
        return Response(
            {"detail": "Пользователь с таким username уже существует."},
            status=400,
        )

    email = username if "@" in username else ""

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
    )

    set_user_full_name(user, name)
    Profile.objects.get_or_create(user=user)

    login(request, user)

    return Response({"detail": "Регистрация выполнена."})


@api_view(["POST"])
def sign_in(request):
    serializer = SignInSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    username = serializer.validated_data["username"]
    password = serializer.validated_data["password"]

    user = authenticate(
        request,
        username=username,
        password=password,
    )

    if user is None:
        return Response(
            {"detail": "Неверный логин или пароль."},
            status=400,
        )

    Profile.objects.get_or_create(user=user)
    login(request, user)

    return Response({"detail": "Вход выполнен."})


@api_view(["POST"])
def sign_out(request):
    logout(request)
    return Response({"detail": "Выход выполнен."})


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def profile_detail(request):
    profile = get_user_profile(request.user)

    if request.method == "GET":
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)

    serializer = ProfileSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    full_name = serializer.validated_data.get("fullName")
    email = serializer.validated_data.get("email")

    if full_name is not None:
        set_user_full_name(request.user, full_name)

    if email is not None:
        email_exists = (
            User.objects.filter(email__iexact=email).exclude(pk=profile.pk).exists()
        )

        if email_exists:
            return Response(
                {"email": "Пользователь с таким email уже существует"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        request.user.email = email
        request.user.save()

    phone_was_provided = "phone" in serializer.validated_data

    if phone_was_provided:
        phone = serializer.validated_data["phone"] or None

        if phone:
            phone_exists = (
                Profile.objects.filter(phone=phone).exclude(pk=profile.pk).exists()
            )

            if phone_exists:
                return Response(
                    {"detail": "Профиль с таким телефоном уже существует."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        profile.phone = phone
        profile.save()

    return Response(ProfileSerializer(profile).data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def profile_password(request):
    serializer = PasswordChangeSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    current_password = serializer.validated_data["currentPassword"]
    new_password = serializer.validated_data["newPassword"]

    if not request.user.check_password(current_password):
        return Response(
            {"detail": "Текущий пароль указан неверно."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        validate_password(new_password, user=request.user)
    except DjangoValidationError as error:
        return Response(
            {"detail": error.messages},
            status=status.HTTP_400_BAD_REQUEST,
        )

    request.user.set_password(new_password)
    request.user.save()

    update_session_auth_hash(request, request.user)

    return Response({"detail": "Пароль успешно изменён."})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def profile_avatar(request):
    profile = get_user_profile(request.user)

    avatar = request.FILES.get("avatar")

    if avatar is None:
        return Response(
            {"detail": "Файл аватара не передан."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    max_size = 2 * 1024 * 1024

    if avatar.size > max_size:
        return Response(
            {"avatar": "Размер фото аватара не должен превышать 2 Mb."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    avatar.seek(0)
    profile.avatar = avatar
    profile.save()

    return Response(ProfileSerializer(profile).data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def account_detail(request):
    profile = get_user_profile(request.user)

    if profile.avatar:
        avatar = {
            "src": profile.avatar.url,
        }
    else:
        avatar = {
            "src": static("frontend/assets/img/icons/user_icon.svg"),
        }

    last_order = (
        Order.objects.filter(
            user=request.user,
            is_archived=False,
        )
        .order_by("-created_at")
        .first()
    )

    last_order_data = None

    if last_order:
        last_order_data = {
            "id": last_order.id,
            "createdAt": last_order.created_at.strftime("%d.%m.%Y %H:%M"),
            "deliveryType": last_order.get_delivery_type_display(),
            "paymentType": last_order.get_payment_type_display(),
            "paymentStatus": last_order.payment_status,
            "status": last_order.get_payment_status_display(),
            "paymentError": last_order.payment_error or "",
            "totalCost": str(last_order.total_cost),
        }

    return Response(
        {
            "fullName": request.user.get_full_name() or request.user.username,
            "avatar": avatar,
            "lastOrder": last_order_data,
        }
    )
