from rest_framework import serializers
from apps.shop.models import Product, Category
from rest_framework.serializers import ValidationError
class BasicProductSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=20)
    price = serializers.DecimalField(max_digits=12, decimal_places=2)
    stock = serializers.IntegerField(min_value=0)

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name','slug']


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'id',
            'category',
            'name',
            'price',
            'stock',
            'description',
            'is_active',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
        ]

        write_only_field = [

        ]

    def valid_price(self, value):
        if value > 10000:
            raise ValidationError('price must be less than 10000')
        return value


    def valid(self, attrs):
        instance = self.instance
        price = attrs.get('price')
        stock = attrs.get('stock')
        if price >= 5000 and stock >= 10:
            raise ValidationError("It's not valid")


        return attrs