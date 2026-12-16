"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.core.cache import cache
from django.http import HttpResponse

# def caching_test(request):
#     # cache.set("mobile:likes", 0)
#     cache.incr("mobile:likes")
#     return HttpResponse(f"likes of mobile: {cache.get("mobile:likes")}")

urlpatterns = [
    path('admin/', admin.site.urls),
    # path('', caching_test),
    path('redis_test/', include('test.urls')),
    path('services/', include('catalog.urls')),
]

# django debug tooolbar
