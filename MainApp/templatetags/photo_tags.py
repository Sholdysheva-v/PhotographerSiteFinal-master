from django import template
from django.db.models import Count, Q
from ..models import PhotoSession, Tag, Client

register = template.Library()

@register.filter(name='currency')
def currency(value):
    """Форматирует значение как валюту"""
    try:
        value = float(value)
        return f"{value:,.2f} ₽".replace(',', ' ')
    except (ValueError, TypeError):
        return value


@register.simple_tag
def get_popular_tags(limit=10):
    """Получает популярные теги с количеством связанных фотосессий"""
    return Tag.objects.annotate(
        session_count=Count('photo_sessions')
    ).filter(session_count__gt=0).order_by('-session_count')[:limit]


@register.inclusion_tag('tags/tag_cloud.html')
def tag_cloud(max_tags=20):
    """Отображает облако тегов"""
    tags = Tag.objects.annotate(
        session_count=Count('photo_sessions')
    ).filter(session_count__gt=0).order_by('-session_count')[:max_tags]
    
    # Вычисляем размеры для облака тегов
    if tags:
        max_count = max(tag.session_count for tag in tags)
        min_count = min(tag.session_count for tag in tags)
        
        for tag in tags:
            # Размер от 1 до 5 в зависимости от популярности
            if max_count == min_count:
                tag.size = 3
            else:
                tag.size = 1 + 4 * (tag.session_count - min_count) / (max_count - min_count)
    
    return {'tags': tags}


@register.simple_tag
def sessions_by_tag(tag_name, limit=5):
    """Получает фотосессии по тегу"""
    try:
        tag = Tag.objects.get(name=tag_name)
        return tag.photo_sessions.all()[:limit]
    except Tag.DoesNotExist:
        return PhotoSession.objects.none()


@register.filter
def has_tag(session, tag_name):
    """Проверяет, есть ли у фотосессии определенный тег"""
    return session.tags.filter(name=tag_name).exists()


@register.simple_tag
def filter_sessions_by_tags(tag_names_list):
    """Фильтрует фотосессии по списку тегов"""
    if not tag_names_list:
        return PhotoSession.objects.all()
    
    # Используем Q объекты для сложной фильтрации
    q_objects = Q()
    for tag_name in tag_names_list:
        q_objects |= Q(tags__name=tag_name)
    
    return PhotoSession.objects.filter(q_objects).distinct()


@register.simple_tag
def get_session_statistics():
    """Получает статистику по фотосессиям"""
    from django.db.models import Avg, Sum, Max, Min
    
    stats = PhotoSession.objects.aggregate(
        total_sessions=Count('id'),
        avg_price=Avg('price'),
        total_revenue=Sum('price'),
        max_price=Max('price'),
        min_price=Min('price'),
        avg_duration=Avg('duration_hours')
    )
    
    return stats


@register.simple_tag
def get_client_sessions(client_id):
    """Получает фотосессии конкретного клиента"""
    try:
        client = Client.objects.get(id=client_id)
        return client.photo_sessions.all().order_by('-created_at')
    except Client.DoesNotExist:
        return PhotoSession.objects.none()
