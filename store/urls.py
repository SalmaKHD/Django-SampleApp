from django.urls import path

from store.views import product_list

urlpatterns = [
    # views.hello is a reference here
    path("products/", product_list)
]