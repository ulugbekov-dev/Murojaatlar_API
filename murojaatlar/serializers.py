from rest_framework import serializers

from .models import Bolim, Murojaat, Xabar


class BolimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bolim
        fields = ["id", "nomi"]


class MurojaatSerializer(serializers.ModelSerializer):
    foydalanuvchi = serializers.CharField(source="foydalanuvchi.username", read_only=True)
    bolim_nomi = serializers.CharField(source="bolim.nomi", read_only=True)
    holat_nomi = serializers.CharField(source="get_holat_display", read_only=True)
    ilova_bor = serializers.BooleanField(source="ilova", read_only=True)

    class Meta:
        model = Murojaat
        fields = [
            "id",
            "foydalanuvchi",
            "bolim",
            "bolim_nomi",
            "mavzu",
            "matn",
            "ilova",
            "ilova_bor",
            "holat",
            "holat_nomi",
            "yaratilgan",
        ]
        read_only_fields = ["holat"]
        extra_kwargs = {"ilova": {"write_only": True}}


class HolatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Murojaat
        fields = ["holat"]
        extra_kwargs = {"holat": {"required": True}}


class XabarSerializer(serializers.ModelSerializer):
    muallif = serializers.CharField(source="muallif.username", read_only=True)

    class Meta:
        model = Xabar
        fields = ["id", "murojaat", "muallif", "matn", "yuborilgan"]

    def validate_murojaat(self, murojaat):
        user = self.context["request"].user
        if not user.is_staff and murojaat.foydalanuvchi != user:
            raise serializers.ValidationError("Bu murojaat sizga tegishli emas.")
        if murojaat.holat == Murojaat.Holat.YOPILGAN:
            raise serializers.ValidationError("Murojaat yopilgan.")
        return murojaat
