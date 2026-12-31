from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.urls import reverse


class StoreSmokeTests(TestCase):
    def test_home_page(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)

    def test_shop_page(self):
        response = self.client.get(reverse('products:shop'))
        self.assertEqual(response.status_code, 200)

    def test_cart_page(self):
        response = self.client.get(reverse('cart:cart'))
        self.assertEqual(response.status_code, 200)
