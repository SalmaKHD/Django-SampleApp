from idlelib.query import Query

from django.db import connection
from django.db.models import Q, F, Count, Func, Value, ExpressionWrapper
from django.db.models.fields import DecimalField
from django.http import HttpResponse
from django.shortcuts import render

from store.models import Product, OrderItem, Order, Customer, Collection


# Create your views here.
def hello(request):
    product = Product.objects.get(pk=1)
    products = list(Product.objects.filter(price__range=(20,30)))
    # chaining calls equal to passing multiple params
    products = list(Product.objects.filter(price__range=(20,30)).filter(collection__id__gt=1))
    # for combining multiple queries (conditions)
    products = list(Product.objects.filter(Q(price__range=(20,30)) | ~Q(collection__id__lt=1)))
    # referencing other columns in a query
    products = list(Product.objects.filter(inventory=F('price')))
    # sorting objects
    products = Product.objects.order_by('price', '-title').earliest('price')
    # limiting results
    products = list(Product.objects.filter(price__range=(20,30))[:5]) # returns 5 first objects
    # select certain fields
    prices = list(Product.objects.values('price'))
    products_price_collection = list(Product.objects.values_list('price', 'collection__title'))
    ordered_products = list(OrderItem.objects.values('product__title').order_by('product__title').distinct())
    product_title = list(Product.objects.only('title'))
    # do inner join
    collection_titles = list(Product.objects.select_related('collection').all())
    product_promotions = list(Product.objects.prefetch_related('promotions').all())
    orders = list(OrderItem.objects.select_related('product', 'order__customer').order_by('order__placed_at'))[:5]
    orders_optimized = list(Order.objects.select_related('customer').prefetch_related('orderitem_set__product').order_by('placed_at'))[:5]
    # aggregate functions
    count = Product.objects.filter(title__icontains='A').aggregate(Count('id'))
    # adding a new field to the result objects
    products = list(Product.objects.all().annotate(double_price=F('price') * 2))
    # calling db functions
    queryset = list(Customer.objects.annotate(
        full_name=Func(F('first_name'), Value(' '), F('last_name'), function='CONCAT')
    ))
    # group by
    result = list(Customer.objects.annotate(orders_count=Count('order')))

    # complex expressions
    discounted_price = ExpressionWrapper(F('price') * 0.8, output_field=DecimalField())
    result = Product.objects.annotate(
        discounted_price=discounted_price
    )

    # other CRUD operations
    # creating an object
    # method 1
    collection = Collection(title = 'Video Games') # bad: when updating field, keyword arg won't update
    # method 2
    collection = Collection()
    collection.title = 'Video Games'
    collection.save()
    #method 3
    collection = Collection.objects.create(title = 'Video Games2') # bad: when updating field, keyword arg won't update

    # updating an object
    # method 1
    collection = Collection.objects.get(pk=11)
    collection.title = 'Video Games3'
    collection.save()
    # method2
    Collection.objects.filter(pk=11).update(title = 'Video Games4')

    # deleting objects
    # .filter().delete(), Collection(pk=11).delete()

    # Raw SQL
    result = list(Product.objects.raw('SELECT * FROM store_product'))
    with connection.cursor() as cursor: # closes cursor automatically
        cursor.execute('SELECT * FROM store_product')
        # execute store procedure
        # cursor.callproc('get_customers', [1,2,3])
    return render(request, "hello.html")

def hello_template(request):
    return render(request, 'hello.html', {
        'name': 'Salma'
    })