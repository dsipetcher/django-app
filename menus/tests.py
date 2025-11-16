from django.template import Context, Template
from django.test import RequestFactory, TestCase

from menus.models import Menu, MenuItem


class DrawMenuTagTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.menu = Menu.objects.create(name='main_menu', title='Основное меню')

        self.home = MenuItem.objects.create(
            menu=self.menu,
            title='Главная',
            named_url='home',
            order=1,
        )
        self.contacts = MenuItem.objects.create(
            menu=self.menu,
            title='Контакты',
            named_url='contacts',
            order=2,
        )
        self.email = MenuItem.objects.create(
            menu=self.menu,
            parent=self.contacts,
            title='Email',
            url='/contacts/email/',
            order=1,
        )

    def render_menu(self, path='/'):
        template = Template("{% load menu_tags %}{% draw_menu 'main_menu' %}")
        request = self.factory.get(path)
        context = Context({'request': request})
        with self.assertNumQueries(1):
            return template.render(context)

    def test_single_query_per_render(self):
        self.render_menu('/')

    def test_active_item_highlighted(self):
        html = self.render_menu('/contacts/')
        self.assertIn('menu__item--active', html)
        self.assertIn('Контакты', html)

    def test_children_shown_only_for_active_branch(self):
        home_html = self.render_menu('/')
        self.assertNotIn('Email', home_html)

        contacts_html = self.render_menu('/contacts/')
        self.assertIn('Email', contacts_html)

# Create your tests here.
