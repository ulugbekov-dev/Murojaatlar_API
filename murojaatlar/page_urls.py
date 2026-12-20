from django.urls import path

from .pages import CSRView, SSRView

urlpatterns = [
    path("", SSRView.as_view(), name="ssr"),
    path("csr/", CSRView.as_view(), name="csr"),
]
