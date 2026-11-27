from http import HTTPStatus

from django.core.serializers import serialize
from django.http import Http404, HttpResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED

from store.models import Product
from store.serializers import ProductSerializer, ProductModelSerializer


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

@api_view(['GET', 'PUT'])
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