from __future__ import annotations

from collections import defaultdict
from typing import Dict, Iterable, List, Optional
from urllib.parse import urlsplit

from django import template
from django.db.models import QuerySet

from menus.models import MenuItem


register = template.Library()


def _normalize_path(url: str) -> str:
    parsed = urlsplit(url)
    return parsed.path or url


def _build_tree(
    items: Iterable[MenuItem],
    url_map: Dict[int, str],
    active_id: Optional[int],
    expanded_ids: set[int],
) -> List[dict]:
    children_map: Dict[Optional[int], List[MenuItem]] = defaultdict(list)
    for item in items:
        children_map[item.parent_id].append(item)

    for siblings in children_map.values():
        siblings.sort(key=lambda obj: (obj.order, obj.title.lower()))

    def build_branch(parent_id: Optional[int]) -> List[dict]:
        branch: List[dict] = []
        for item in children_map.get(parent_id, []):
            is_expanded = item.id in expanded_ids
            node = {
                'item': item,
                'url': url_map[item.id],
                'is_active': item.id == active_id,
                'is_expanded': is_expanded,
                'show_children': is_expanded,
                'children': build_branch(item.id),
            }
            branch.append(node)
        return branch

    return build_branch(None)


@register.inclusion_tag('menus/menu.html', takes_context=True)
def draw_menu(context, menu_name: str):
    request = context.get('request')
    current_path = request.path if request else '/'

    queryset: QuerySet[MenuItem] = MenuItem.objects.filter(menu__name=menu_name).order_by(
        'parent_id', 'order', 'title'
    )
    items = list(queryset)
    if not items:
        return {'menu_tree': [], 'menu_name': menu_name}

    url_map = {item.id: item.resolve_url() for item in items}
    normalized_current = _normalize_path(current_path)

    active_id = None
    for item_id, url in url_map.items():
        if _normalize_path(url) == normalized_current:
            active_id = item_id
            break

    parent_map = {item.id: item.parent_id for item in items}
    expanded_ids: set[int] = set()
    if active_id:
        cursor = active_id
        while cursor:
            expanded_ids.add(cursor)
            cursor = parent_map.get(cursor)

    tree = _build_tree(items, url_map, active_id, expanded_ids)
    return {
        'menu_tree': tree,
        'menu_name': menu_name,
        'request_path': current_path,
    }

