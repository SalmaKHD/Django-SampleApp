from decimal import Decimal
from itertools import product

from django.core.validators import validate_email
from django.db import transaction
from django.db.models.fields import IntegerField
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListCreateAPIView

from store.models import Product, Collection, Review, Cart, CartItem, Customer, Order, OrderItem
from store.signals import order_created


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

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer()
    total_price = serializers.SerializerMethodField(method_name='calculate_total_price')
    def calculate_total_price(self, cart_item: CartItem):
        return cart_item.quantity * cart_item.product.price

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'quantity', 'total_price']

class AddCardItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField()
    class Meta:
        model = CartItem
        fields = ['id', 'product_id', 'quantity']

    def validate_product_id(self, value):
        if not Product.objects.filter(pk=value).exists():
            raise serializers.ValidationError('product does not exist')
        return value

    def save(self, **kwargs):
        product_id = self.validated_data['product_id']
        cart_id = self.context.get('cart_id')
        quantity = self.validated_data['quantity']
        try:
            cart_item = CartItem.objects.get(cart_id=cart_id, product_id = product_id)
            cart_item.quantity += quantity
            cart_item.save()
            self.instance = cart_item
        except CartItem.DoesNotExist:
            self.instance = CartItem.objects.create(product_id = product_id, cart_id=cart_id, quantity = quantity)

        return self.instance

class CartSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total_price']

class CustomerSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(read_only=True)

    class Meta:
        model = Customer
        fields = ['id', 'user_id', 'birth_date', 'phone', 'membership']

class OrderSerializer(serializers.ModelSerializer):
    order_items = CartItemSerializer(many=True)
    class Meta:
        model = Order
        fields = ['id', 'customer', 'placed_at', 'payment_status', 'order_items']

class CreateOrderSerializer(serializers.Serializer):
    cart_id = serializers.UUIDField()

    def validate_cart_id(self, cart_id):
        if not Cart.objects.filter(pk=cart_id).exists():
            raise serializers.ValidationError('Cart does not exist')
        if CartItem.objects.filter(cart_id=cart_id).count() == 0:
            raise serializers.ValidationError('cart items cannot be empty')
        return cart_id

    def save(self, **kwargs):
        with transaction.atomic() :
            cart_id = self.validated_data['cart_id']
            user_id = self.context.get('user_id')

            customer = Customer.objects.get(user_id=user_id)
            order = Order.objects.create(customer=customer)

            cart_items = CartItem.objects.select_related('product').filter(cart_id = cart_id)
            order_items = [
                OrderItem(
                     order=order,
                     product=item.product,
                     quantity=item.quantity,
                     unit_price=item.product.price
             ) for item in cart_items
            ]
            OrderItem.objects.bulk_create(order_items)
            order_created.send_robust(self.__class__, order=order)

            Cart.objects.get(pk=cart_id).delete()



