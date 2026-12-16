from django.urls import path
from . import views

urlpatterns = [
    path('test',views.Caching_test.as_view())
]