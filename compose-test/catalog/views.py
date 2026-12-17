from django.shortcuts import render
from django.core.cache import cache
from django.views import View
from django.http import HttpResponse
from .models import Service
from .constants import CACHE_KEY

class Service_List(View):

    # without using cache
    # def get(self, request):
    #     # print("client ip seen by Django:", request.META.get("REMOTE_ADDR"))
    #     services = Service.objects.all()
    #     items = "".join(f"<li>{s.name}  -  NPR {s.price}</li>"for s in services)

    #     return HttpResponse(f"<html> <body> <h1> Services </h1> <ul> {items} </ul> </body> </html>")

    # using cache
    def get(self, request):
        services = cache.get(CACHE_KEY)

        if services is None:
            print("cache MISS: reading from the database")
            services = list(Service.objects.values("name", "price"))
            cache.set(CACHE_KEY, services, timeout=120)
        else:
            print("cache HIT: no database query")

        items = "".join(f"<li>{s['name']}  -  NPR {s['price']}</li>"for s in services)
        return HttpResponse(f"<html> <body> <h1> Services </h1> <ul> {items} </ul> </body> </html>")        

