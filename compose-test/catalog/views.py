from django.shortcuts import render
from django.views import View
from django.http import HttpResponse
from .models import Service

class Service_List(View):
    def get(self, request):
        services = Service.objects.all()
        items = "".join(f"<li>{s.name}  -  NPR {s.price}</li>"for s in services)

        return HttpResponse(f"<html> <body> <h1> Services </h1> <ul> {items} </ul> </body> </html>")
