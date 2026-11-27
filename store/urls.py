from django.urls import path

from store.views import product_list, product_detail, collection_list, collection_detail, ProductListView, \
    ProductDetailView, CollectionListView, CollectionDetailView

urlpatterns = [
    # views.hello is a reference here
    path("products/", ProductListView.as_view()),
    path('products/<int:pk>', ProductDetailView.as_view()),
    path('collections/', CollectionListView.as_view()),
    path('collections/<int:pk>', CollectionDetailView.as_view())
]