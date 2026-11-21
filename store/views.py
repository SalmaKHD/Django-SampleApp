from django.http import Http404, HttpResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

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
        serializer = ProductSerializer(data=request.data)
        return Response(serializer.validated_data)
    else:
        return Response('invalid method')

@api_view()
def product_detail(request, id):
    try:
        product = Product.objects.get(pk=id)
        # ALTERNATIVE SAFE WAY
        product = get_object_or_404(Product, pk=id)
        serializer = ProductModelSerializer(product) # returns a dict
        return Response(serializer.data) # returns json data
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)