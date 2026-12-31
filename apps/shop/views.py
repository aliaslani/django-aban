
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import CreateView, DetailView, FormView, ListView, UpdateView, detail
from rest_framework.authentication import BasicAuthentication, SessionAuthentication
from rest_framework.decorators import api_view, action, permission_classes
from rest_framework.permissions import  AllowAny, IsAdminUser, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework import status
from apps.core.exceptions import DomainError
from apps.core.mixins import PageTitleMixin, StaffRequiredMixin
from apps.shop.filters import ProductFilter
from apps.shop.serializers import CategorySerializer, ProductSerializer
from apps.shop.permissions import IsAdminOrReadOnly
from .dto import CartLine
from .forms import PricingForm, ProductForm, ProductUpdateForm
from .models import Category, Product
from .repositories import DjangoProductRepository
from .services import PricingService, ProductService
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.pagination import PageNumberPagination
from apps.shop.paginations import StandardPagination
from django.core.cache import cache
from django.views.decorators.cache import cache_page
from apps.shop.tasks import send_deactivation_email

# def product_list(request):
#     products = Prouct.object.all()
#     return render(request, 'product_list.html', {'products':products})

# class ProductCountView(View)
#     def get(self):
#         asdkfjaldsf
#
#     def post(self):
#         skasdjflaksjdf
# # class ProductListView(ListView):
# #     model = Product
# #     template_name = 'shop/product_list.html'
# #     context_object_name = 'products'
# #
# #     def get_queryset(self) -> QuerySet[_M]:
# #         return Product.objects.active()
# #


class ProductBaseListView(PageTitleMixin, ListView):
    model = Product
    template_name = "shop/product_list.html"
    context_object_name = "products"
    paginate_by = 20


class ProductListView(ProductBaseListView):
    page_title = "Products"

    def get_queryset(self):
        return ProductService.get_public_products()


class InactiveProductListView(
    StaffRequiredMixin, PermissionRequiredMixin, ProductBaseListView
):
    permission_required = "shop.view_product"
    page_title = "Inactive products"

    def get_queryset(self):
        return super().get_queryset().filter(is_active=False)


class ProductDetailView(PageTitleMixin, DetailView):
    page_title = "Product details"
    model = Product
    template_name = "shop/product_detail.html"

    def get_queryset(self):
        return Product.objects.active()


class ProductCreateView(
    StaffRequiredMixin, PermissionRequiredMixin, PageTitleMixin, CreateView
):
    permission_required = "shop.add_product"
    page_title = "Create product"
    model = Product
    form_class = ProductForm
    template_name = "shop/product_form.html"
    success_url = reverse_lazy("product-list")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Product created.")
        return response


class ProductUpdateView(
    StaffRequiredMixin, PermissionRequiredMixin, PageTitleMixin, UpdateView
):
    permission_required = "shop.change_product"
    page_title = "Update product"
    model = Product
    form_class = ProductUpdateForm
    template_name = "shop/product_form.html"
    success_url = reverse_lazy("product-list")


class ProductPricingView(PageTitleMixin, FormView):
    page_title = "Calculate price"
    template_name = "shop/pricing.html"
    form_class = PricingForm

    def dispatch(self, request, *args, **kwargs):
        self.product = get_object_or_404(Product.objects.active(), pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return super().get_context_data(product=self.product, **kwargs)

    def form_valid(self, form):
        try:
            result = PricingService(DjangoProductRepository()).calculate(
                [CartLine(self.product.pk, form.cleaned_data["quantity"])]
            )
        except DomainError as exc:
            form.add_error(None, str(exc))
            return self.form_invalid(form)
        return self.render_to_response(self.get_context_data(form=form, result=result))


@api_view(["GET"])
def health_check(request):
    return Response({"status": "healthy", "project": "Bazarche", "version": "1.0"})


@api_view(['GET','POST'])
def product_list(request):
    if request.method == 'GET':
        cached_products = cache.get('products')
        if cached_products: 
            return Response(
            cached_products
        )
        products = Product.objects.select_related("category").all()
        serializer = ProductSerializer(products, many=True)
        cache.set('products', serializer.data, timeout=60*5)
        return Response(
            serializer.data
        )
    serializer = ProductSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    cache.delete('products')
    return Response(
        serializer.data,
        status = status.HTTP_201_CREATED
    )
@cache_page(60 * 5)
@api_view(['GET','PUT','PATCH','DELETE'])
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'GET':
        serializer = ProductSerializer(product)
        return Response(serializer.data)
    elif request.method in ['PUT','PATCH']:
        serializer = ProductSerializer(product, data=request.data,partial=request.method == 'PATCH')
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            serializer.data, status=status.HTTP_201_CREATED
        )
    product.delete()
    return Response(
        status=status.HTTP_204_NO_CONTENT
    )


@method_decorator(cache_page(60 * 5), name='dispatch')
class ProductViewSet(ModelViewSet):
    queryset = Product.objects.select_related('category').all()
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend] 
    filterset_class = ProductFilter
    search_fields = [
        'name',
        'description',
        'category__name',
    ]
    ordering_fields = [
        'price',
        'name',
        'created_at',
    ]
    ordering = ['-created_at', '-id']

    pagination_class = StandardPagination
    
    def get_permissions(self):
        if self.action in [
            'list',
            'get',
            'available',
            'deactivate'
            ]:
            return [AllowAny()]
        return [IsAdminOrReadOnly()]



    @action(methods=['get'], detail=False)
    def available(self, request):
        queryset = self.get_queryset().filter(is_active=True, stock__gt=0)
        queryset = self.filter_queryset(queryset)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(
                serializer.data
            )
        serializer = self.get_serializer(queryset, many=True)
        return Response(
            serializer.data
        )

    @action(methods=['post'], detail=True, permission_classes=[AllowAny])
    def deactivate(self, request, pk=None):
        product= self.get_object()
        product.is_active = False
        product.save(update_fields=['is_active'])
        send_deactivation_email.delay(subject='product deactivated', to='admin@bazarche.ir', 
        content=f'product {product} has been deactivated')
        return Response(
            {"message": "Product deactivate"},
            status=status.HTTP_200_OK
        )



    


class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer



class ProfileAPIView(APIView):
    authentication_classes = [BasicAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "id": request.user.pk,
                "username": request.user.get_username(),
                "email": request.user.email

            }
        )


        