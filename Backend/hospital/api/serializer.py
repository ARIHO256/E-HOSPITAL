from userauths.models import User, Profile
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import BookAppointmentSlot, AppointmentSlot, Doctor


# =========================
# JWT Token Serializer
# =========================
class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['full_name'] = user.full_name
        token['email'] = user.email
        token['username'] = user.username
        try:
            token['teacher_id'] = user.teacher.id
        except AttributeError:
            token['teacher_id'] = 0
        return token


# =========================
# User Registration Serializer
# =========================
class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['role', 'username', 'full_name', 'email', 'password', 'password2']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        role = validated_data.get('role', 'patient')
        username = validated_data.get('username') or validated_data['email'].split("@")[0]

        user = User.objects.create(
            full_name=validated_data['full_name'],
            email=validated_data['email'],
            username=username,
            role=role
        )
        user.set_password(validated_data['password'])
        user.save()
        return user


# =========================
# Profile Serializer
# =========================
class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = "__all__"


# =========================
# Doctor Serializers
# =========================
class DoctorRegisterSerializer(serializers.ModelSerializer):
    user = UserRegisterSerializer()  # Nested user creation
    picture = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = Doctor
        fields = [
            'id', 'picture', 'user', 'specialization', 'position',
            'description', 'age', 'certifications',
            'experience_years', 'education', 'consultation_fee'
        ]

    def create(self, validated_data):
        user_data = validated_data.pop('user')
        user_data['role'] = 'doctor'
        user_serializer = UserRegisterSerializer(data=user_data)
        user_serializer.is_valid(raise_exception=True)
        user = user_serializer.save()

        doctor = Doctor.objects.create(user=user, **validated_data)
        return doctor


class DoctorLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class DoctorListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = '__all__'
        depth = 1  # Include nested user info


# =========================
# Appointment Serializers
# =========================
class AppointmentSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppointmentSlot
        fields = ['id', 'doctor', 'date', 'start_time', 'end_time', 'is_booked', 'patient']
        read_only_fields = ['is_booked', 'patient']


class AvailableAppointmentSlotSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='doctor.__str__', read_only=True)

    class Meta:
        model = AppointmentSlot
        fields = ['id', 'doctor', 'doctor_name', 'date', 'start_time', 'end_time', 'is_booked']
        read_only_fields = ['id', 'doctor_name', 'is_booked']


class BookAppointmentSlotSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(max_length=15)
    symptoms = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = BookAppointmentSlot
        fields = ['id', 'email', 'phone', 'slot', 'patient', 'symptoms', 'booked_at']
        read_only_fields = ['booked_at']

    def validate_slot(self, value):
        if value.is_booked:
            raise serializers.ValidationError("This slot is already booked.")
        return value

    def create(self, validated_data):
        slot = validated_data['slot']
        slot.is_booked = True
        slot.patient = validated_data['patient']
        slot.save()
        return super().create(validated_data)


# =========================
# Prompt Serializer for AI Model
# =========================
class PromptSerializer(serializers.Serializer):
    query = serializers.CharField(required=False, allow_blank=True)
    image = serializers.ImageField(required=False)
