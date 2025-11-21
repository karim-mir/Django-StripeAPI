from django.db import models


class Item(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    price = models.IntegerField(verbose_name="Цена в центах")

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ["-price"]

    def __str__(self):
        return self.name

    def get_price_in_dollars(self):
        """Конвертирует цену из центов в доллары и форматирует"""
        return f"${self.price / 100:.2f}"
