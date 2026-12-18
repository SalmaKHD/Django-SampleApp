from django.db.models import Count, Sum, ExpressionWrapper, F, DecimalField
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.decorators import api_view, action
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.generics import get_object_or_404, RetrieveAPIView, RetrieveUpdateDestroyAPIView, CreateAPIView, \
    GenericAPIView
from rest_framework.mixins import CreateModelMixin, RetrieveModelMixin, DestroyModelMixin, UpdateModelMixin
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAuthenticatedOrReadOnly, IsAdminUser
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED, HTTP_204_NO_CONTENT, HTTP_405_METHOD_NOT_ALLOWED
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet, GenericViewSet

from store.filters import ProductFilter
from store.models import Product, Collection, OrderItem, Cart, CartItem, Customer, Order
from store.pagination import DefaultPagination
from store.permissions import IsAdminOrReadOnly, FullDjangoModelPermissions, ViewOrderHistoryPermission
from store.serializers import ProductSerializer, ProductModelSerializer, CollectionSerializer, \
    CollectionModelSerializer, ReviewSerializer, CartSerializer, CartItemSerializer, AddCardItemSerializer, \
    CustomerSerializer, OrderSerializer, CreateOrderSerializer


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductModelSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    pagination_class = DefaultPagination
    search_fields = ['title', 'description']
    ordering_fields = ['price', 'last_update']

    # leave delete function as customized
    def destroy(self, request, *args, **kwargs):
        # avoid retrieve object twice
        if OrderItem.objects.filter(product_id = kwargs['pk']).count() > 0:
            return Response({'error': 'associated order items'}, status=HTTP_405_METHOD_NOT_ALLOWED)

        return super().destroy(request, *args, **kwargs)

class ProductListView(APIView):
    def get(self, request):
        queryset = Product.objects.select_related('collection').all()
        serializer = ProductSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(selfself, request):
        serializer = ProductModelSerializer(data=request.data)
        # if(serializer.is_valid()):
        #     return Response(serializer.validated_data)
        # else:
        #     return Response(serializer.errors, status = HTTPStatus.BAD_REQUEST)
        # or
        serializer.is_valid(raise_exception=True)
        print(serializer.validated_data)
        serializer.save()
        return Response(serializer.data, status=HTTP_201_CREATED)

class ProductDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductModelSerializer

    # leave delete function as customized
    def delete(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        if product.orderitem_set.count() > 0:
            return Response({'error': 'associated order items'}, status=HTTP_405_METHOD_NOT_ALLOWED)
        product.delete()
        return Response(status=HTTP_204_NO_CONTENT)

class CollectionListView(APIView):
    def get(self, request):
        queryset = Collection.objects.annotate(products_count=Count('products')).all()
        serializer = CollectionSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CollectionModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response('OK', status=HTTP_201_CREATED)

class CollectionDetailView(RetrieveAPIView):
    queryset = Collection.objects.annotate(products_count=Count('products'))
    serializer_class = CollectionSerializer

    # alternative way of defining queryset where applying logic may be needed
    def get_queryset(self):
        print("Custom logic processing")
        return Collection.objects.annotate(products_count=Count('products'))

# Create your views here.
@api_view(['GET', 'POST'])
def product_list(request):
    if request.method == 'GET':
        queryset = Product.objects.select_related('collection').all()
        serializer = ProductSerializer(queryset, many=True)
        return Response(serializer.data)
    elif request.method == 'POST':
        serializer = ProductModelSerializer(data=request.data)
        # if(serializer.is_valid()):
        #     return Response(serializer.validated_data)
        # else:
        #     return Response(serializer.errors, status = HTTPStatus.BAD_REQUEST)
        # or
        serializer.is_valid(raise_exception=True)
        print(serializer.validated_data)
        serializer.save()
        return Response(serializer.data, status = HTTP_201_CREATED)

    else:
        return Response('invalid method')

@api_view(['GET', 'PUT', 'DELETE'])
def product_detail(request, id):
    product = Product.objects.get(pk=id)
    # ALTERNATIVE SAFE WAY
    product = get_object_or_404(Product, pk=id)
    if request.method == 'GET':
        try:
            serializer = ProductModelSerializer(product) # returns a dict
            return Response(serializer.data) # returns json data
        except Product.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
    elif request.method == 'PUT':
        serializer = ProductModelSerializer(instance=product, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status = HTTP_200_OK)
    elif request.method == 'DELETE':
        if product.orderitem_set.count() > 0:
            return Response({'error': 'associated order items'}, status=HTTP_405_METHOD_NOT_ALLOWED)
        product.delete()
        return Response(status=HTTP_204_NO_CONTENT)

@api_view(['GET', 'POST'])
def collection_list(request):
    if request.method == 'GET':
        queryset = Collection.objects.annotate(products_count = Count('products')).all()
        serializer = CollectionSerializer(queryset, many=True)
        return Response(serializer.data)
    elif request.method == 'POST':
        serializer = CollectionModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response('OK', status = HTTP_201_CREATED)

@api_view(['GET'])
def collection_detail(request, id):
    collection = get_object_or_404(Collection.objects.annotate(products_count=Count('products')), pk=id)
    serializer = CollectionSerializer(collection)
    return Response(serializer.data)


class ReviewViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ReviewSerializer


class CartViewSet(CreateModelMixin,
                  RetrieveModelMixin,
                  DestroyModelMixin,
                  GenericViewSet):
    queryset = Cart.objects.prefetch_related('items__product').annotate(
        total_price=Sum(
            ExpressionWrapper(
                F('items__quantity') * F('items__product__price'),
                output_field=DecimalField(
                    max_digits=12,
                    decimal_places=2
                )
            )
        )
    )

    serializer_class = CartSerializer

class CartItemsViewSet(ModelViewSet):
    def get_queryset(self):
        queryset = (CartItem.objects.filter(cart_id=self.kwargs['cart_pk'])
                    .select_related('product').all())
    def get_serializer_context(self):
        return {'cart_id': self.kwargs['cart_pk']}

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return CartItemSerializer
        elif self.request.method == 'POST':
            return AddCardItemSerializer
        return None

class CustomerViewSet(ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [FullDjangoModelPermissions]

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        else:
            return [IsAuthenticated()]

    @action(detail=True, permission_classes=[ViewOrderHistoryPermission])
    def history(self, request, pk):
        return Response('ok')

# define an action
#     @action(detail=False, methods=['GET', 'PUT'], permission_classes = [IsAuthenticated])
    @action(detail=False, methods=['GET', 'PUT'], permission_classes = [IsAuthenticated])
    def me(self, request):
        (customer, created) = Customer.objects.get_or_create(user_id = request.user.id)
        if request.method == 'GET':
            serializer = CustomerSerializer(customer)
            return Response(serializer.data)
        elif request.method == 'PUT':
            serializer = CustomerSerializer(customer, data = request.user.id)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        return None

class OrderViewSet(ModelViewSet):
    http_method_names = ['get', 'patch', 'delete', 'head', 'options']

    def get_permissions(self):
        if self.request.method in ['PATCH', 'DELETE']:
            return IsAdminUser()
        return IsAuthenticated()

# override built-in create method (for get request)
    def create(self, request, *args, **kwargs):
        serializer = CreateOrderSerializer(data=request.data, context={'user_id': self.request.user.id})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        response_serializer = OrderSerializer(order)
        return Response(response_serializer.data)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return OrderSerializer
        elif self.request.method == 'POST':
            return CreateOrderSerializer
        return None

    def get_queryset(self):
        if self.request.user.is_staff:
            return Order.objects.prefetch_related('order_items__product')
        else:
            (customer_id, created) = Customer.objects.only('id').get_or_create(user_id=self.request.user.id)
            return Order.objects.filter(customer_id=customer_id).prefetch_related('order_items__product')