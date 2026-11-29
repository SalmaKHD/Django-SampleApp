from django.urls import path, include
from rest_framework.routers import SimpleRouter, DefaultRouter

from store.views import product_list, product_detail, collection_list, collection_detail, ProductListView, \
    ProductDetailView, CollectionListView, CollectionDetailView, ProductViewSet

router = DefaultRouter()
router.register('products-view', ProductViewSet)

urlpatterns = [
    # views.hello is a reference here
    path('', include(router.urls)),
    path("products/", ProductListView.as_view()),
    path('products/<int:pk>', ProductDetailView.as_view()),
    path('collections/', CollectionListView.as_view()),
    path('collections/<int:pk>', CollectionDetailView.as_view())
]