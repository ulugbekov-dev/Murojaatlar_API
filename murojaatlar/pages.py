from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, TemplateView

from .models import Murojaat


class SSRView(LoginRequiredMixin, ListView):
    template_name = "ssr.html"
    paginate_by = 10

    def get_queryset(self):
        queryset = Murojaat.objects.select_related("bolim", "foydalanuvchi")
        if not self.request.user.is_staff:
            queryset = queryset.filter(foydalanuvchi=self.request.user)
        soz = self.request.GET.get("q", "").strip()
        if soz:
            queryset = queryset.filter(mavzu__icontains=soz)
        return queryset


class CSRView(LoginRequiredMixin, TemplateView):
    template_name = "csr.html"
