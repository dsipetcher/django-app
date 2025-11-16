from django.core.exceptions import ValidationError
from django.db import models
from django.urls import NoReverseMatch, reverse


class Menu(models.Model):
    name = models.SlugField(
        max_length=50,
        unique=True,
        verbose_name='Системное имя',
        help_text="Используется в template tag, например {% draw_menu 'main_menu' %}",
    )
    title = models.CharField(
        max_length=150,
        verbose_name='Название',
        help_text='Отображаемое имя меню в админке',
    )

    class Meta:
        ordering = ['title']
        verbose_name = 'Меню'
        verbose_name_plural = 'Меню'

    def __str__(self) -> str:
        return self.title or self.name


class MenuItem(models.Model):
    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Меню',
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='Родительский пункт',
    )
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    url = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='URL',
        help_text='Абсолютный или относительный URL',
    )
    named_url = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Named URL',
        help_text='Имя URL из urls.py. Если заполнено, будет использовано в приоритете',
    )
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')

    class Meta:
        ordering = ['parent_id', 'order', 'title']
        verbose_name = 'Пункт меню'
        verbose_name_plural = 'Пункты меню'

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        super().clean()
        if not self.url and not self.named_url:
            raise ValidationError('Укажите либо URL, либо named URL.')
        if self.parent and self.parent.menu_id != self.menu_id:
            raise ValidationError('Родительский пункт должен принадлежать тому же меню.')
        if self.parent and self.parent_id == self.id:
            raise ValidationError('Пункт меню не может ссылаться сам на себя.')

    def resolve_url(self) -> str:
        if self.named_url:
            try:
                return reverse(self.named_url)
            except NoReverseMatch:
                pass
        return self.url or '#'

# Create your models here.
