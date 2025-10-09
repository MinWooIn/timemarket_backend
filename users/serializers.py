from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


# 회원가입용
class SignUpSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'nickname', 'email', 'password', 'profile_image']  # profile_image 추가

    def create(self, validated_data):
        profile_image = validated_data.pop('profile_image', None)  # 프로필 이미지 꺼내기(없으면 None)
        user = User.objects.create_user(
            nickname=validated_data["nickname"],
            email=validated_data.get("email"),
            password=validated_data["password"]
        )
        if profile_image:
            user.profile_image = profile_image
            user.save()
        return user


# 사용자 정보 조회 및 수정용
class UserSerializer(serializers.ModelSerializer):
    profile_image = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'nickname', 'email', 'profile_image']

    def get_profile_image(self, obj):
        request = self.context.get('request')
        if obj.profile_image and request:
            return request.build_absolute_uri(obj.profile_image.url)
        return None


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    default_error_messages = {
        'invalid_current_password': '현재 비밀번호가 올바르지 않습니다.'
    }

    def validate_current_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            self.fail('invalid_current_password')
        return value

    def validate_new_password(self, value):
        validate_password(value, self.context['request'].user)
        return value


# 로그인용 (JWT 커스터마이징 가능)
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    # username_field를 nickname으로 설정
    username_field = 'nickname'

    def validate(self, attrs):
        data = super().validate(attrs)
        data.update({
            'nickname': self.user.nickname,
            'email': self.user.email,
        })
        return data
