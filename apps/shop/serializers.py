from rest_framework import serializers

from apps.shop.models import Category, Product


class BasicProductSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=20)
    price = serializers.DecimalField(max_digits=12, decimal_places=2)
    stock = serializers.IntegerField(min_value=0)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class ProductSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(read_only=True, source="category")
    is_available = serializers.SerializerMethodField()
    stock_status = serializers.SerializerMethodField()

    # out_of_stock => 0
    # low_stock => 1 to 5
    # in_stock => more than 5
    def get_stock_status(self, obj):
        if obj.stock == 0:
            return "out_of_stock"
        elif obj.stock <= 5:
            return "low_stock"
        return "in_stock"

    def get_is_available(self, obj):
        return bool(obj.is_active and obj.stock)
    

    class Meta:
        model = Product
        fields = (
            "id",
            "category",
            "category_detail",
            "stock_status",
            "name",
            "is_available",
            "price",
            "stock",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_price(self, value):
        if value > 10000:
            raise serializers.ValidationError("Price must be at most 10000.")
        return value

    def validate(self, attrs):
        price = attrs.get("price", getattr(self.instance, "price", None))
        stock = attrs.get("stock", getattr(self.instance, "stock", 0))
        if price is not None and price >= 5000 and stock >= 10:
            raise serializers.ValidationError(
                "Stock must be below 10 when the price is 5000 or more."
            )
        return attrs
