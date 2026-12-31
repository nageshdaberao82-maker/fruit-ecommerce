from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import ContactEnquiry


def contact(request):
    if request.method == 'POST':
        required = ('name', 'email', 'mobile', 'subject', 'message')
        data = {field: request.POST.get(field, '').strip() for field in required}
        if not all(data.values()):
            messages.error(request, 'Please complete all fields.')
        else:
            ContactEnquiry.objects.create(**data)
            messages.success(request, 'Thank you! Your enquiry has been submitted.')
            return redirect('contact:contact')
    return render(request, 'contact/contact.html')
