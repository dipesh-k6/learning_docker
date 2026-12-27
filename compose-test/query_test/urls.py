from django.urls import path
from query_test.views import Data1,Data2

urlpatterns = [
    path('', Data1.as_view(), name='more_query'),
    path('lq/', Data2.as_view(), name='less_query')
]