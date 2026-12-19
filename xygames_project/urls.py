from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "XY Games Administration"
admin.site.site_title = "XY Games Admin"
admin.site.index_title = "Store data"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("store.urls")),
]