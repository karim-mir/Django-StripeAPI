from django.core.management.base import BaseCommand
from stripe_api.models import Item

class Command(BaseCommand):
    help = "Заполнет базу данных тестовыми данными"

    def handle(self, *args, **options):
        items_data = [
            {
                "name": "Iphone 15 Pro",
                "description": "Новый смартфон Apple с новой камерой",
                "price": 99900,
            },
            {
                "name": "Macbook Air M2",
                "description": "Легкий и мощный ноутбук для работы",
                "price": 119900,
            },
            {
                "name": "AirPods Pro",
                "description": "Беспроводные наушники с шумоподавлением",
                "price": 24900,
            },
            {
                "name": "Apple Watch Series 9",
                'description': "Умные часы с расширенными функциями здоровья",
                "price": 39900,
            },
            {
                "name": "iPad Air",
                "description": "Универсальный планшет для работы и развлечений",
                "price": 59900,
            },
        ]

        created_count = 0
        for item_data in items_data:
            item, created = Item.objects.get_or_create(
                name=item_data["name"],
                defaults=item_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f"Создан товар: {item.name}")
                )

            else:
                self.stdout.write(
                    self.style.WARNING(f"Товар уже существует: {item.name}")
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Успешно создано {created_count} товаров из {len(items_data)}"
            )
        )
