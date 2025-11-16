from django.contrib import admin

from .models import Menu, MenuItem


class MenuItemInline(admin.TabularInline):
    model = MenuItem
    extra = 0
    fields = ('title', 'parent', 'order', 'url', 'named_url')
    show_change_link = True


@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ('title', 'name')
    search_fields = ('title', 'name')
    prepopulated_fields = {'name': ('title',)}
    inlines = [MenuItemInline]


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'menu', 'parent', 'order')
    list_filter = ('menu',)
    search_fields = ('title', 'url', 'named_url')
    ordering = ('menu', 'parent__id', 'order', 'title')

# Register your models here.
