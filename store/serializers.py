from decimal import Decimal
from itertools import product

from rest_framework import serializers
from rest_framework.generics import ListCreateAPIView

from store.models import Product, Collection, Review, Cart


class CollectionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(max_length=255)
    products_count = serializers.IntegerField(allow_null=True)

class ProductSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(max_length=255)
    unit_price = serializers.DecimalField(max_digits=6, decimal_places=2, source='price')
    price_with_tax = serializers.SerializerMethodField(method_name='calculate_tax')
    # retrieve id of collection
    collection = serializers.PrimaryKeyRelatedField(
        queryset= Collection.objects.all()
    )
    #retrieve string representation of collection
    collection_string = serializers.StringRelatedField(source='collection')
    # retrieve collection object
    collection_object = CollectionSerializer(source='collection')
    #retrieve hyperlink
    # collection-hyperlink = serializers.HyperlinkedRelatedField()

    def calculate_tax(self, product: Product):
        return product.price * Decimal(1.1)

    # def validate(self, ddata):
    #     return serializers.ValidationError()
    #     return data

class CollectionModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Collection
        fields = ['id', 'title', 'products_count']
    products_count = serializers.IntegerField()

class ProductModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'title', 'slug', 'description', 'inventory', 'price', 'price_with_tax', 'collection']
    price_with_tax = serializers.SerializerMethodField(method_name='calculate_tax')
    def calculate_tax(self, product: Product):
        return product.price * Decimal(1.1)

    # override create and update methods
    def create(self, validated_data):
        # operation
        return super().create(validated_data)

    def update(self, instance, validated_data):
        return super().update(instance, validated_data)


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'date', 'name', 'description', 'product']

class CartSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)

    class Meta:
        model = Cart
        fields = ['id']



