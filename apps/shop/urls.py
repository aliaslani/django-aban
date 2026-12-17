from django.urls import path
import rest_framework
from rest_framework.routers import DefaultRouter, SimpleRouter

from . import views

router = SimpleRouter()
router.register(
    "products",
    views.ProductViewSet,
    basename="product",
)

router.register(
    "categories",
    views.CategoryViewSet,
    basename='category'
)
urlpatterns = [
    path("", views.ProductListView.as_view(), name="product-list"),
    path("inactive/", views.InactiveProductListView.as_view(), name="product-inactive"),
    path("create/", views.ProductCreateView.as_view(), name="product-create"),
    path("<int:pk>/", views.ProductDetailView.as_view(), name="product-detail"),
    path("<int:pk>/edit/", views.ProductUpdateView.as_view(), name="product-update"),
    path("<int:pk>/price/", views.ProductPricingView.as_view(), name="product-price"),
    path("api/v1/health/", views.health_check, name='health_check'),
    # path("products/", views.product_list, name='product_list'),
    # path("products/<int:pk>/", views.product_detail, name='product_detail'),


]

urlpatterns += router.urls

