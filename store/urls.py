from django.urls import path

from store.views import product_list, product_detail, collection_list, collection_detail

urlpatterns = [
    # views.hello is a reference here
    path("products/", product_list),
    path('products/<int:id>', product_detail),
    path('collections/', collection_list),
    path('collections/<int:id>', collection_detail)
]