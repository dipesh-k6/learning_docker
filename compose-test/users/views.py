from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views import View
from .models import Profile


class Users(View):
    def get(self, request):
        all_users = Profile.objects.all()
        return render(request, "users/home.html", context={"all_users": all_users})

    def post(self, request):
        action = request.POST.get("action")

        if action == "create":
            name = request.POST.get("name")
            email = request.POST.get("email")
            age = request.POST.get("age")
            address = request.POST.get("address")
            image = request.FILES.get("image")

            Profile.objects.create(
                name=name, email=email, age=age, address=address, image=image
            )

        elif action == "update":
            profile_id = request.POST.get("profile_id")
            user_profile = Profile.objects.get(pk=profile_id)
            image = request.FILES.get("image")

            user_profile.name = request.POST.get("name")
            user_profile.email = request.POST.get("email")
            user_profile.age = request.POST.get("age")
            user_profile.address = request.POST.get("address")
            if image:
                user_profile.image = image

            user_profile.save()

        elif action == "delete":
            profile_id = request.POST.get("profile_id")
            user_profile = Profile.objects.get(pk=profile_id)

            user_profile.delete()

        return redirect("display_users_page")
