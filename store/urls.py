from django.urls import path, include
from rest_framework.routers import SimpleRouter, DefaultRouter
from rest_framework_nested import routers
from rest_framework_nested.routers import NestedSimpleRouter

from store.views import product_list, product_detail, collection_list, collection_detail, ProductListView, \
    ProductDetailView, CollectionListView, CollectionDetailView, ProductViewSet, ReviewViewSet, CartViewSet, \
    CartItemsViewSet, CustomerViewSet, OrderViewSet

router = DefaultRouter()
router.register('products-view', ProductViewSet)
router.register('carts', CartViewSet)
router.register('customers', CustomerViewSet)
carts_router = routers.NestedDefaultRouter(router, 'carts', lookup='cart')
carts_router.register('items', CartItemsViewSet, basename='cart-items')
router.register('orders', OrderViewSet, basename='orders')

router2 = routers.DefaultRouter()
# products_router = routers.NestedDefaultRouter(router2, 'products', lookup='product_pk')
# products_router.register('reviews', ReviewViewSet, 'product-reviews')

urlpatterns = [
    # views.hello is a reference here
    path('', include(router.urls)),
    path('', include(carts_router.urls)),
    # path(r'', include(products_router.urls)),
    path("products/", ProductListView.as_view()),
    path('products/<int:pk>', ProductDetailView.as_view()),
    path('collections/', CollectionListView.as_view()),
    path('collections/<int:pk>', CollectionDetailView.as_view()),
]