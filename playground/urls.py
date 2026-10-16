from django.urls import path

from playground import views

#URLConf
urlpatterns = [
    # views.hello is a reference here
    path("hello/", views.hello),
    path('hello-template', views.hello_template)
]