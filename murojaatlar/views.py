from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .filters import MurojaatFilter
from .models import Bolim, Murojaat, Xabar
from .permissions import AdminYokiOqish
from .serializers import BolimSerializer, HolatSerializer, MurojaatSerializer, XabarSerializer
from .utils import FAYL_SXEMA, fayl_javobi


class BolimViewSet(viewsets.ModelViewSet):
    queryset = Bolim.objects.all()
    serializer_class = BolimSerializer
    permission_classes = [IsAuthenticated, AdminYokiOqish]
    search_fields = ["nomi"]


class MurojaatViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Murojaat.objects.select_related("foydalanuvchi", "bolim")
    serializer_class = MurojaatSerializer
    filterset_class = MurojaatFilter
    search_fields = ["mavzu", "matn"]
    ordering_fields = ["mavzu", "yaratilgan"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(foydalanuvchi=self.request.user.id)

    def perform_create(self, serializer):
        serializer.save(foydalanuvchi=self.request.user)

    @extend_schema(responses=FAYL_SXEMA)
    @action(detail=True, url_path="yuklab-olish")
    def yuklab_olish(self, request, pk=None):
        return fayl_javobi(self.get_object().ilova)

    @extend_schema(request=HolatSerializer, responses=MurojaatSerializer)
    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def holat(self, request, pk=None):
        murojaat = self.get_object()
        serializer = HolatSerializer(murojaat, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(self.get_serializer(murojaat).data)


class XabarViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Xabar.objects.select_related("muallif")
    serializer_class = XabarSerializer
    filterset_fields = ["murojaat"]
    ordering_fields = ["yuborilgan"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(murojaat__foydalanuvchi=self.request.user.id)

    @transaction.atomic
    def perform_create(self, serializer):
        murojaat = serializer.save(muallif=self.request.user).murojaat
        # Xodim birinchi marta javob yozsa, murojaat ishga olingan hisoblanadi
        if self.request.user.is_staff and murojaat.holat == Murojaat.Holat.YANGI:
            murojaat.holat = Murojaat.Holat.JARAYONDA
            murojaat.save(update_fields=["holat"])
