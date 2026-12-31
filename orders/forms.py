from django import forms


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=150)
    mobile = forms.CharField(max_length=15)
    email = forms.EmailField()
    address = forms.CharField(widget=forms.Textarea)
    city = forms.CharField(max_length=100)
    state = forms.CharField(max_length=100)
    pin_code = forms.CharField(max_length=10)
    payment_method = forms.ChoiceField(choices=(('cod', 'Cash on Delivery'), ('razorpay', 'Razorpay Online Payment')))
