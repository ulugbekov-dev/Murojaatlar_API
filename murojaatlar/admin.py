from django.contrib import admin

from .models import Bolim, Murojaat, Xabar


@admin.register(Bolim)
class BolimAdmin(admin.ModelAdmin):
    list_display = ["nomi"]
    search_fields = ["nomi"]


@admin.register(Murojaat)
class MurojaatAdmin(admin.ModelAdmin):
    list_display = ["mavzu", "foydalanuvchi", "bolim", "holat"]
    list_filter = ["holat", "bolim"]
    search_fields = ["mavzu"]


@admin.register(Xabar)
class XabarAdmin(admin.ModelAdmin):
    list_display = ["murojaat", "muallif", "yuborilgan"]
    search_fields = ["matn"]
