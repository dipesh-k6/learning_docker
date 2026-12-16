from django.shortcuts import render
from django.core.cache import cache
from django.http import HttpResponse
from django.views import View

class Caching_test(View):
    def get(self, request):
        mobile_likes = cache.get("mobile:likes")
        
        if mobile_likes is None:
          cache.set("mobile:likes", 0)
          mobile_likes = 0
        else:
           mobile_likes = cache.incr("mobile:likes")

        return HttpResponse(f"likes on mobile: {mobile_likes}")