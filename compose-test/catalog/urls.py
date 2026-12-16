from django.urls import path
from .views import Service_List
urlpatterns = [
    path("", Service_List.as_view(), name='services')
]