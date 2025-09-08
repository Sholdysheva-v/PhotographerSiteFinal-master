from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, Http404
from datetime import datetime
from django.db import models
from django.db.models import Q, Count, Avg, Sum, Max, Min, F, Value, ExpressionWrapper, Case, When
from django.db.models.functions import Concat
from .models import (
    PhotoSession, PhotoSessionType, PhotoSessionStatus,
    Tag, Client, Portfolio, Category, Photo
)



def index(request):
    # Получаем рекомендуемые фотосессии из БД
    featured_sessions = PhotoSession.objects.filter(is_featured=True).prefetch_related('tags')[:6]
    
    # Получаем популярные теги
    popular_tags = Tag.objects.annotate(
        session_count=Count('photo_sessions')
    ).filter(session_count__gt=0).order_by('-session_count')[:10]
    
    # Статистика по сайту
    stats = PhotoSession.objects.aggregate(
        total_sessions=Count('id'),
        avg_price=Avg('price'),
        total_revenue=Sum('price')
    )
    
    context = {
        'title': 'Фотоуслуги',
        'current_year': datetime.now().year,
        'featured_sessions': featured_sessions,
        'popular_tags': popular_tags,
        'stats': stats,
    }

    return render(request, 'index.html', context)

def order(request, order_id):
    if order_id == 1:
        order_data = {
            'order_id': order_id,
            'order_exists': True,
            'order_date': '25.04.2025',
            'order_status': 'Фотографии в обработке',
            'delivery_address': 'г. Новосибирск, ул. Фрунзе, д. 19',
            'items': [
                {'name': 'Фотосессия питомца', 'quantity': 1, 'price': 4000},
                {'name': 'Ландшафтная съемка"', 'quantity': 1, 'price': 2000},
            ],
            'total_price': 6000,
        }
    else:
        raise Http404("Заказ не найден")
    return render(request, 'order.html', order_data)


def date_delivery(request, year, month, day):
    delivery_date = datetime(year, month, day)
    min_date = datetime(2023, 5, 10)  # Минимальная дата доставки
    
    if delivery_date < min_date:
        return redirect('index')
    
    return HttpResponse(f"Фотосъемка назначена на {day}.{month}.{year}")

def page_not_found(request, exception):
    return render(request, '404.html', {
        'error_message': str(exception)
    }, status=404)

def photo_sessions_list(request):
    """Список всех фотосессий"""
    sessions = PhotoSession.objects.active().annotate(
        price_with_tax=ExpressionWrapper(
            F('price') * 1.2,
            output_field=models.DecimalField(max_digits=10, decimal_places=2)
        ),
        status_display=Concat(
            Value('Статус: '),
            F('status'),
            output_field=models.CharField()
        ),
        tags_count=Count('tags')  # Добавляем подсчет тегов
    )
    
    # Фильтрация по типу
    session_type = request.GET.get('type')
    if session_type and session_type in [choice[0] for choice in PhotoSessionType.choices]:
        sessions = sessions.filter(session_type=session_type)
    
    # Фильтрация по статусу
    status = request.GET.get('status')
    if status and status in [choice[0] for choice in PhotoSessionStatus.choices]:
        sessions = sessions.filter(status=status)
        
    # Фильтрация по тегам
    tag = request.GET.get('tag')
    if tag:
        sessions = sessions.filter(tags__name=tag)
    
    # Сортировка
    sort_by = request.GET.get('sort', '-created_at')  # По умолчанию сортировка по дате создания
    
    # Допустимые варианты сортировки
    allowed_sorts = {
        'price_asc': 'price',           # Цена по возрастанию
        'price_desc': '-price',         # Цена по убыванию
        'title_asc': 'title',           # Название по алфавиту
        'title_desc': '-title',         # Название по алфавиту (убывание)
        'date_asc': 'created_at',       # Дата по возрастанию
        'date_desc': '-created_at',     # Дата по убыванию (новые сначала)
        'duration_asc': 'duration_hours',   # Длительность по возрастанию
        'duration_desc': '-duration_hours', # Длительность по убыванию
        'tags_asc': 'tags_count',       # По количеству тегов (возрастание)
        'tags_desc': '-tags_count',     # По количеству тегов (убывание)
    }
    
    if sort_by in allowed_sorts:
        sessions = sessions.order_by(allowed_sorts[sort_by])
    else:
        sessions = sessions.order_by('-created_at')  # Значение по умолчанию
    
    # Варианты сортировки для шаблона
    sort_options = [
        ('date_desc', 'Новые сначала'),
        ('date_asc', 'Старые сначала'),
        ('price_asc', 'Цена: по возрастанию'),
        ('price_desc', 'Цена: по убыванию'),
        ('title_asc', 'Название: А-Я'),
        ('title_desc', 'Название: Я-А'),
        ('duration_asc', 'Длительность: короткие сначала'),
        ('duration_desc', 'Длительность: длинные сначала'),
        ('tags_asc', 'Теги: меньше → больше'),
        ('tags_desc', 'Теги: больше → меньше'),
    ]
    
    # Получаем все доступные теги для фильтрации
    all_tags = Tag.objects.annotate(
        session_count=Count('photo_sessions')
    ).filter(session_count__gt=0).order_by('-session_count')
    
    context = {
        'sessions': sessions,
        'session_types': PhotoSessionType.choices,
        'session_statuses': PhotoSessionStatus.choices,
        'sort_options': sort_options,
        'current_type': session_type,
        'current_status': status,
        'current_sort': sort_by,
        'current_tag': tag,
        'all_tags': all_tags,
    }
    
    return render(request, 'photo_sessions_list.html', context)


def photo_session_detail(request, slug):
    """Детальная информация о фотосессии по слагу"""
    session = get_object_or_404(PhotoSession, slug=slug)
    
    # Похожие фотосессии того же типа
    related_sessions = PhotoSession.objects.filter(
        session_type=session.session_type
    ).exclude(id=session.id).filter(is_featured=True)[:3]
    
    # Получаем теги с дополнительной информацией
    session_tags = session.tags.annotate(
        sessions_count=Count('photo_sessions'),
        avg_price=Avg('photo_sessions__price')
    )
    
    # Агрегированная информация о фотосессии
    session_stats = PhotoSession.objects.filter(id=session.id).aggregate(
        photo_count=Count('photos'),
        total_duration=Sum('duration_hours'),
    )
    
    context = {
        'session': session,
        'related_sessions': related_sessions,
        'session_tags': session_tags,
        'session_stats': session_stats,
    }
    
    return render(request, 'photo_session_detail.html', context)


def photo_sessions_by_type(request, session_type):
    """Фотосессии определенного типа"""
    if session_type not in [choice[0] for choice in PhotoSessionType.choices]:
        raise Http404("Тип фотосессии не найден")
    
    sessions = PhotoSession.objects.by_type(session_type)
    type_display = dict(PhotoSessionType.choices)[session_type]
    
    context = {
        'sessions': sessions,
        'session_type': session_type,
        'type_display': type_display,
    }
    
    return render(request, 'photo_sessions_by_type.html', context)


def sessions_by_tag(request, tag_name):
    """Фотосессии по конкретному тегу"""
    tag = get_object_or_404(Tag, name=tag_name)
    sessions = tag.photo_sessions.all()
    
    context = {
        'sessions': sessions,
        'tag': tag,
        'tag_name': tag_name,
    }
    
    return render(request, 'sessions_by_tag.html', context)


def tag_list(request):
    """Список всех тегов с статистикой"""
    tags = Tag.objects.annotate(
        session_count=Count('photo_sessions'),
        avg_session_price=Avg('photo_sessions__price'),
        total_revenue=Sum('photo_sessions__price')
    ).filter(session_count__gt=0).order_by('-session_count')
    
    context = {
        'tags': tags,
    }
    
    return render(request, 'tag_list.html', context)


def client_dashboard(request, client_id):
    """Панель клиента с его фотосессиями"""
    client = get_object_or_404(Client, id=client_id)
    
    # Статистика по клиенту
    client_stats = client.photo_sessions.aggregate(
        total_sessions=Count('id'),
        total_spent=Sum('price'),
        avg_session_price=Avg('price'),
        max_session_price=Max('price')
    )
    
    # Последние фотосессии
    recent_sessions = client.photo_sessions.order_by('-created_at')[:5]
    
    context = {
        'client': client,
        'client_stats': client_stats,
        'recent_sessions': recent_sessions,
    }
    
    return render(request, 'client_dashboard.html', context)


def portfolio_detail(request, portfolio_id):
    """Детальная информация о портфолио"""
    portfolio = get_object_or_404(Portfolio, id=portfolio_id)
    
    # Основная фотосессия портфолио
    main_session = getattr(portfolio, 'main_session', None)
    
    context = {
        'portfolio': portfolio,
        'main_session': main_session,
    }
    
    return render(request, 'portfolio_detail.html', context)


def statistics_view(request):
    """Страница со статистикой по сайту"""
    from django.db.models.functions import Extract, Trunc
    
    # Общая статистика
    general_stats = PhotoSession.objects.aggregate(
        total_sessions=Count('id'),
        completed_sessions=Count('id', filter=Q(status=PhotoSessionStatus.COMPLETED)),
        avg_price=Avg('price'),
        total_revenue=Sum('price'),
        max_price=Max('price'),
        min_price=Min('price')
    )
    
    # Статистика по типам
    type_stats = PhotoSession.objects.values('session_type').annotate(
        count=Count('id'),
        avg_price=Avg('price'),
        total_revenue=Sum('price')
    ).order_by('-total_revenue')
    
    # Статистика по статусам
    status_stats = PhotoSession.objects.values('status').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Топ клиентов (используем F для вычисления средней траты)
    top_clients = Client.objects.annotate(
        session_count=Count('photo_sessions'),
        total_spent=Sum('photo_sessions__price'),
        avg_spent_per_session=F('total_spent') / F('session_count'),
        client_status=Case(
            When(total_spent__gt=50000, then=Value('VIP')),
            When(total_spent__gt=25000, then=Value('Премиум')),
            default=Value('Стандарт'),
            output_field=models.CharField(),
        )
    ).filter(session_count__gt=0).order_by('-total_spent')[:10]
    
    # Популярные теги
    popular_tags = Tag.objects.annotate(
        usage_count=Count('photo_sessions')
    ).filter(usage_count__gt=0).order_by('-usage_count')[:15]
    
    context = {
        'general_stats': general_stats,
        'type_stats': type_stats,
        'status_stats': status_stats,
        'top_clients': top_clients,
        'popular_tags': popular_tags,
    }
    
    return render(request, 'statistics.html', context)
