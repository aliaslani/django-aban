from django.contrib import admin
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.views import PasswordResetView
from django.contrib.sites.models import Site
from django.contrib.sites.shortcuts import get_current_site
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from apps.shop.views import ProfileAPIView


# class SiteAwarePasswordResetForm(PasswordResetForm):
#     def save(self, *, request, **kwargs):
#         try:
#             get_current_site(request)
#         except Site.DoesNotExist:
#             kwargs["domain_override"] = request.get_host()
#         return super().save(request=request, **kwargs)


urlpatterns = [
    path("", RedirectView.as_view(pattern_name="product-list", permanent=False)),
    path("admin/", admin.site.urls),
    # path(
    #     "accounts/password_reset/",
    #     PasswordResetView.as_view(form_class=SiteAwarePasswordResetForm),
    #     name="password_reset",
    # ),
    path("accounts/", include("django.contrib.auth.urls")),
    path("products/", include("apps.shop.urls")),
    path("blog/", include("apps.blog.urls")),
    path('api-auth/', include('rest_framework.urls')),
    path('profile/', ProfileAPIView.as_view(),),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(), name='swagger-ui'),
    path('api/schema/redoc/',SpectacularRedocView.as_view(), name='redoc'),
]
