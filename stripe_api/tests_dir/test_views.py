from django.test import TestCase, Client, RequestFactory
from django.urls import reverse
from unittest.mock import patch, MagicMock
import json
from ..models import Item


class ViewTests(TestCase):

    def setUp(self):
        """Настройка тестовых данных"""
        self.client = Client()
        self.factory = RequestFactory()

        # Создаем тестовый товар
        self.item = Item.objects.create(
            name="Test Item",
            description="Test Description",
            price=1999  # $19.99
        )

        # Тестовые Stripe ключи
        self.stripe_public_key = "pk_test_123"
        self.stripe_secret_key = "sk_test_123"


class ItemDetailViewTest(ViewTests):

    @patch.dict('os.environ', {'STRIPE_PUBLIC_KEY': 'pk_test_123'})
    def test_item_detail_success(self):
        """Тест успешного отображения деталей товара"""
        url = reverse('item_detail', args=[self.item.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'stripe_api/item_detail.html')
        self.assertContains(response, self.item.name)
        self.assertContains(response, self.item.description)
        self.assertContains(response, 'pk_test_123')

    def test_item_detail_not_found(self):
        """Тест отображения 404 для несуществующего товара"""
        url = reverse('item_detail', args=[999])  # Несуществующий ID
        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)


class CreateCheckoutSessionTest(ViewTests):

    def setUp(self):
        super().setUp()
        self.url = reverse('create_checkout_session', args=[self.item.id])

    @patch('stripe.checkout.Session.create')
    @patch.dict('os.environ', {'STRIPE_SECRET_KEY': 'sk_test_123'})
    def test_create_checkout_session_success(self, mock_stripe_create):
        """Тест успешного создания checkout session"""
        # Мокаем ответ Stripe
        mock_session = MagicMock()
        mock_session.id = 'cs_test_123'
        mock_stripe_create.return_value = mock_session

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')

        response_data = json.loads(response.content)
        self.assertEqual(response_data, {'id': 'cs_test_123'})

        # Проверяем, что Stripe API был вызван с правильными параметрами
        mock_stripe_create.assert_called_once()
        call_args = mock_stripe_create.call_args[1]

        self.assertEqual(call_args['payment_method_types'], ['card'])
        self.assertEqual(call_args['mode'], 'payment')
        self.assertIn('success_url', call_args)
        self.assertIn('cancel_url', call_args)

        # Проверяем line_items
        line_items = call_args['line_items']
        self.assertEqual(len(line_items), 1)
        self.assertEqual(line_items[0]['quantity'], 1)

        price_data = line_items[0]['price_data']
        self.assertEqual(price_data['currency'], 'usd')
        self.assertEqual(price_data['unit_amount'], self.item.price)
        self.assertEqual(price_data['product_data']['name'], self.item.name)
        self.assertEqual(price_data['product_data']['description'], self.item.description)

    @patch('stripe.checkout.Session.create')
    @patch.dict('os.environ', {'STRIPE_SECRET_KEY': 'sk_test_123'})
    def test_create_checkout_session_stripe_error(self, mock_stripe_create):
        """Тест обработки ошибки Stripe"""
        # Мокаем исключение Stripe
        mock_stripe_create.side_effect = Exception("Stripe API error")

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')

        response_data = json.loads(response.content)
        self.assertEqual(response_data, {'error': 'Stripe API error'})

    def test_create_checkout_session_item_not_found(self):
        """Тест создания сессии для несуществующего товара"""
        url = reverse('create_checkout_session', args=[999])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)


class SuccessViewTest(ViewTests):

    def test_success_view(self):
        """Тест страницы успешной оплаты"""
        url = reverse('success')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'stripe_api/success.html')


class CancelViewTest(ViewTests):

    def test_cancel_view(self):
        """Тест страницы отмены оплаты"""
        url = reverse('cancel')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'stripe_api/cancel.html')


class IntegrationTests(ViewTests):
    """Интеграционные тесты"""

    @patch('stripe.checkout.Session.create')
    @patch.dict('os.environ', {
        'STRIPE_PUBLIC_KEY': 'pk_test_123',
        'STRIPE_SECRET_KEY': 'sk_test_123'
    })
    def test_full_flow(self, mock_stripe_create):
        """Тест полного потока: детали товара -> создание сессии"""
        # 1. Проверяем страницу деталей товара
        detail_url = reverse('item_detail', args=[self.item.id])
        detail_response = self.client.get(detail_url)
        self.assertEqual(detail_response.status_code, 200)

        # 2. Проверяем создание checkout session
        mock_session = MagicMock()
        mock_session.id = 'cs_test_123'
        mock_stripe_create.return_value = mock_session

        session_url = reverse('create_checkout_session', args=[self.item.id])
        session_response = self.client.get(session_url)
        self.assertEqual(session_response.status_code, 200)

        session_data = json.loads(session_response.content)
        self.assertEqual(session_data['id'], 'cs_test_123')

    def test_urls_resolution(self):
        """Тест разрешения URL"""
        # Проверяем, что URL правильно разрешаются
        self.assertEqual(reverse('item_detail', args=[1]), '/item/1/')
        self.assertEqual(reverse('create_checkout_session', args=[1]), '/buy/1/')
        self.assertEqual(reverse('success'), '/success/')
        self.assertEqual(reverse('cancel'), '/cancel/')
