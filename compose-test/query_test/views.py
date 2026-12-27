from django.shortcuts import render, redirect
# from django.contrib import messages
from django.views import View
from .models import Category,Items

class Data1(View):
    def get(self, request):
        return render(request, 'query_test/morequery.html')

    def post(self, request):
        load = request.POST.get("load")

        if load == "Item":
            items = Items.objects.all()
            # messages.success(request, 'data fetched')
            return render(request, 'query_test/morequery.html', {'items_with_category':items})
        elif load == "Category":
            category = Category.objects.all()
            return render(request, 'query_test/morequery.html', {'category_with_items':category})
        else:
            return redirect('more_query')

class Data2(View):
    def get(self, request):
        return render(request, 'query_test/lessquery.html')

    def post(self, request):
        load = request.POST.get("load")
        
        if load == "Item":
            items = Items.objects.all().select_related('category')
            return render(request, 'query_test/lessquery.html', {'items_with_category':items})
        elif load == "Category":
            category = Category.objects.all().prefetch_related('items')
            return render(request, 'query_test/lessquery.html', {'category_with_items':category})
        else:
            return redirect('less_query')
