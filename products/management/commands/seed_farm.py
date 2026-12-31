from django.core.management.base import BaseCommand
from products.models import Category, Product


class Command(BaseCommand):
    help = 'Seed initial farm categories and sample products'

    def handle(self, *args, **options):
        categories = ['Seasonal Fruits', 'Tropical Fruits', 'Farm Fresh', 'Nuts & Fresh Produce']
        category_objs = []
        for name in categories:
            obj, _ = Category.objects.get_or_create(name=name)
            category_objs.append(obj)
        names = [
            ('Mango', 'Aamba'), ('Guava', 'Peru'), ('Red Dragon Fruit', ''),
            ('Custard Apple', 'Sitaphal'), ('Papaya', ''), ('Coconut', 'Naral'),
            ('Fig', 'Anjeer'), ('Drumstick', 'Shevga'), ('Lemon', 'Limbu'),
            ('Cashew', 'Kaju'), ('Jamun', 'Jambhul'), ('Amla', 'Awala'),
        ]
        for index, (name, local_name) in enumerate(names):
            display_name = f'{name} ({local_name})' if local_name else name
            product, created = Product.objects.get_or_create(
                name=display_name,
                defaults={
                    'description': f'Fresh {name.lower()} sourced with care. Price and availability are configured by the administrator.',
                    'price': '0.00',
                    'stock': 50,
                    'category': category_objs[index % len(category_objs)],
                    'status': 'active',
                    'is_featured': index < 8,
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created {display_name}'))
        self.stdout.write(self.style.SUCCESS('Seed complete. Configure real prices in Django Admin.'))
