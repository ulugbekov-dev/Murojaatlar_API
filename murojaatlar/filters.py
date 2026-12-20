import django_filters

from .models import Murojaat


class MurojaatFilter(django_filters.FilterSet):
    sana_dan = django_filters.DateFilter(field_name="yaratilgan", lookup_expr="date__gte")
    sana_gacha = django_filters.DateFilter(field_name="yaratilgan", lookup_expr="date__lte")

    class Meta:
        model = Murojaat
        fields = ["bolim", "holat"]
