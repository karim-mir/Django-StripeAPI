from django.test import TestCase
from django.db import models
from ..models import Item


class ItemModelTest(TestCase):
    """Тесты для models.py"""

    def setUp(self):
        """Создание тестового объекта для использования в тестах"""
        self.item = Item.objects.create(
            name="Test Item",
            description="Test Description",
            price=1999  # $19.99 в центах
        )

    def test_item_creation(self):
        """Тест создания объекта Item"""
        self.assertEqual(self.item.name, "Test Item")
        self.assertEqual(self.item.description, "Test Description")
        self.assertEqual(self.item.price, 1999)
        self.assertTrue(isinstance(self.item, Item))

    def test_item_string_representation(self):
        """Тест строкового представления объекта"""
        self.assertEqual(str(self.item), "Test Item")

    def test_get_price_in_dollars(self):
        """Тест метода конвертации цены в доллары"""
        # Тест с ценой 1999 центов
        self.assertEqual(self.item.get_price_in_dollars(), "$19.99")

        # Тест с ценой 1000 центов
        item2 = Item.objects.create(
            name="Item 2",
            description="Desc 2",
            price=1000
        )
        self.assertEqual(item2.get_price_in_dollars(), "$10.00")

        # Тест с ценой 0 центов
        item3 = Item.objects.create(
            name="Item 3",
            description="Desc 3",
            price=0
        )
        self.assertEqual(item3.get_price_in_dollars(), "$0.00")

        # Тест с ценой 5 центов
        item4 = Item.objects.create(
            name="Item 4",
            description="Desc 4",
            price=5
        )
        self.assertEqual(item4.get_price_in_dollars(), "$0.05")

    def test_item_meta_options(self):
        """Тест мета-опций модели"""
        meta = Item._meta
        self.assertEqual(meta.verbose_name, "Товар")
        self.assertEqual(meta.verbose_name_plural, "Товары")
        self.assertEqual(meta.ordering, ["-price"])

    def test_item_fields(self):
        """Тест полей модели"""
        # Проверка существования полей
        self.assertTrue(hasattr(Item, 'name'))
        self.assertTrue(hasattr(Item, 'description'))
        self.assertTrue(hasattr(Item, 'price'))

        # Проверка типов полей
        name_field = Item._meta.get_field('name')
        self.assertIsInstance(name_field, models.CharField)
        self.assertEqual(name_field.max_length, 100)
        self.assertEqual(name_field.verbose_name, "Название")

        description_field = Item._meta.get_field('description')
        self.assertIsInstance(description_field, models.TextField)
        self.assertEqual(description_field.verbose_name, "Описание")

        price_field = Item._meta.get_field('price')
        self.assertIsInstance(price_field, models.IntegerField)
        self.assertEqual(price_field.verbose_name, "Цена в центах")

    def test_ordering(self):
        """Тест ordering - сортировки по убыванию цены"""
        # Создаем дополнительные объекты
        Item.objects.create(name="Cheap", description="Cheap item", price=500)
        Item.objects.create(name="Expensive", description="Expensive item", price=3000)

        items = Item.objects.all()

        # Проверяем, что объекты отсортированы по убыванию цены
        prices = [item.price for item in items]
        self.assertEqual(prices, sorted(prices, reverse=True))

    def test_name_max_length(self):
        """Тест максимальной длины поля name"""
        # Попытка создать объект с именем длиннее 100 символов
        long_name = "a" * 101
        item = Item(name=long_name, description="Test", price=1000)

        with self.assertRaises(Exception):
            item.full_clean()
