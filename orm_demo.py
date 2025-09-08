#!/usr/bin/env python3
"""
Демонстрация ORM-функций Django для задания 8

Этот скрипт демонстрирует:
1. Методы выборки записей (first, last, count и др.)
2. Классы Q, F и Values
3. Агрегирующие функции (Count, Sum, Max, Min, Avg)
4. Группировку записей
5. Вычисления на стороне СУБД (Trunc, Length и др.)
"""

import os
import sys
import django
from datetime import date
from decimal import Decimal

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PhotographerSite.settings')
django.setup()

from django.db.models import (
    Q, F, Count, Sum, Max, Min, Avg, 
    Value, Case, When, IntegerField
)
from django.db.models.functions import (
    Concat, Upper, Lower, Length, Trunc, Extract
)
from MainApp.models import (
    PhotoSession, PhotoSessionType, PhotoSessionStatus,
    Tag, Client, Portfolio, Category, Photo
)

def print_header(title):
    """Печатает заголовок раздела"""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")

def print_subheader(title):
    """Печатает подзаголовок"""
    print(f"\n{'-'*40}")
    print(f" {title}")
    print(f"{'-'*40}")

def demo_basic_query_methods():
    """Демонстрация базовых методов выборки записей"""
    print_header("1. МЕТОДЫ ВЫБОРКИ ЗАПИСЕЙ (first, last, count и др.)")
    
    print_subheader("1.1 Методы first(), last(), count()")
    
    # Количество записей
    total_sessions = PhotoSession.objects.count()
    print(f"Общее количество фотосессий: {total_sessions}")
    
    # Первая запись
    first_session = PhotoSession.objects.first()
    print(f"Первая фотосессия: {first_session}")
    
    # Последняя запись
    last_session = PhotoSession.objects.last()
    print(f"Последняя фотосессия: {last_session}")
    
    print_subheader("1.2 Методы exists(), get(), filter()")
    
    # Проверка существования
    has_portrait_sessions = PhotoSession.objects.filter(
        session_type=PhotoSessionType.PORTRAIT
    ).exists()
    print(f"Есть ли портретные фотосессии: {has_portrait_sessions}")
    
    # Получение одной записи
    try:
        portrait_session = PhotoSession.objects.get(session_type=PhotoSessionType.PORTRAIT)
        print(f"Портретная фотосессия: {portrait_session}")
    except PhotoSession.MultipleObjectsReturned:
        print("Найдено несколько портретных фотосессий")
    except PhotoSession.DoesNotExist:
        print("Портретных фотосессий не найдено")
    
    # Фильтрация
    completed_count = PhotoSession.objects.filter(
        status=PhotoSessionStatus.COMPLETED
    ).count()
    print(f"Количество завершенных фотосессий: {completed_count}")
    
    print_subheader("1.3 Методы distinct(), order_by()")
    
    # Уникальные типы фотосессий
    unique_types = PhotoSession.objects.values_list(
        'session_type', flat=True
    ).distinct()
    print(f"Уникальные типы фотосессий: {list(unique_types)}")
    
    # Сортировка
    expensive_sessions = PhotoSession.objects.order_by('-price')[:3]
    print("Топ-3 дорогие фотосессии:")
    for session in expensive_sessions:
        print(f"  {session.title}: {session.price} ₽")

def demo_q_objects():
    """Демонстрация класса Q для сложных запросов"""
    print_header("2. КЛАСС Q ДЛЯ СЛОЖНЫХ ЗАПРОСОВ")
    
    print_subheader("2.1 Логическое И (AND)")
    
    # Портретные И завершенные фотосессии
    portrait_completed = PhotoSession.objects.filter(
        Q(session_type=PhotoSessionType.PORTRAIT) & 
        Q(status=PhotoSessionStatus.COMPLETED)
    )
    print(f"Завершенные портретные фотосессии: {portrait_completed.count()}")
    
    print_subheader("2.2 Логическое ИЛИ (OR)")
    
    # Портретные ИЛИ свадебные фотосессии
    portrait_or_wedding = PhotoSession.objects.filter(
        Q(session_type=PhotoSessionType.PORTRAIT) |
        Q(session_type=PhotoSessionType.WEDDING)
    )
    print(f"Портретные или свадебные фотосессии: {portrait_or_wedding.count()}")
    
    print_subheader("2.3 Логическое НЕ (NOT)")
    
    # Не отмененные фотосессии
    not_cancelled = PhotoSession.objects.filter(
        ~Q(status=PhotoSessionStatus.CANCELLED)
    )
    print(f"Не отмененные фотосессии: {not_cancelled.count()}")
    
    print_subheader("2.4 Сложные комбинации")
    
    # Дорогие (>15000) портретные ИЛИ любые свадебные
    complex_query = PhotoSession.objects.filter(
        (Q(session_type=PhotoSessionType.PORTRAIT) & Q(price__gt=15000)) |
        Q(session_type=PhotoSessionType.WEDDING)
    )
    print(f"Сложный запрос (дорогие портретные ИЛИ свадебные): {complex_query.count()}")
    
    # Показываем результаты
    print("Результаты сложного запроса:")
    for session in complex_query:
        print(f"  {session.title}: {session.session_type}, {session.price} ₽")

def demo_f_objects():
    """Демонстрация класса F для работы с полями"""
    print_header("3. КЛАСС F ДЛЯ РАБОТЫ С ПОЛЯМИ")
    
    print_subheader("3.1 Сравнение полей между собой")
    
    # Фотосессии, где цена больше длительности * 1000
    expensive_per_hour = PhotoSession.objects.filter(
        price__gt=F('duration_hours') * 1000
    )
    print(f"Дорогие за час фотосессии: {expensive_per_hour.count()}")
    
    print_subheader("3.2 Математические операции с F")
    
    # Вычисляем стоимость за час
    sessions_with_hourly_rate = PhotoSession.objects.annotate(
        hourly_rate=F('price') / F('duration_hours')
    ).order_by('-hourly_rate')
    
    print("Фотосессии с расчетом стоимости за час:")
    for session in sessions_with_hourly_rate[:5]:
        print(f"  {session.title}: {session.hourly_rate:.2f} ₽/час")
    
    print_subheader("3.3 Обновление с использованием F")
    
    # Увеличиваем цену всех портретных фотосессий на 10%
    updated_count = PhotoSession.objects.filter(
        session_type=PhotoSessionType.PORTRAIT
    ).update(
        price=F('price') * Decimal('1.1')
    )
    print(f"Обновлено цен портретных фотосессий: {updated_count}")
    
    # Возвращаем цены обратно
    PhotoSession.objects.filter(
        session_type=PhotoSessionType.PORTRAIT
    ).update(
        price=F('price') / Decimal('1.1')
    )
    print("Цены возвращены к исходным значениям")

def demo_values_and_annotations():
    """Демонстрация Values и аннотаций"""
    print_header("4. VALUES И АННОТАЦИИ")
    
    print_subheader("4.1 Метод values()")
    
    # Получаем только нужные поля
    session_info = PhotoSession.objects.values(
        'title', 'price', 'session_type'
    )[:3]
    print("Информация о фотосессиях (только нужные поля):")
    for info in session_info:
        print(f"  {info['title']}: {info['price']} ₽, тип: {info['session_type']}")
    
    print_subheader("4.2 Метод values_list()")
    
    # Получаем как список кортежей
    session_prices = PhotoSession.objects.values_list('title', 'price')[:3]
    print("Названия и цены фотосессий:")
    for title, price in session_prices:
        print(f"  {title}: {price} ₽")
    
    # Плоский список
    only_titles = PhotoSession.objects.values_list('title', flat=True)[:5]
    print(f"Только названия: {list(only_titles)}")
    
    print_subheader("4.3 Аннотации с вычисляемыми полями")
    
    # Добавляем вычисляемые поля
    sessions_annotated = PhotoSession.objects.annotate(
        title_length=Length('title'),
        price_per_hour=F('price') / F('duration_hours'),
        is_expensive=Case(
            When(price__gt=20000, then=Value(True)),
            default=Value(False),
            output_field=IntegerField()
        )
    )
    
    print("Фотосессии с дополнительными полями:")
    for session in sessions_annotated[:3]:
        print(f"  {session.title} (длина: {session.title_length} символов)")
        print(f"    Цена за час: {session.price_per_hour:.2f} ₽")
        print(f"    Дорогая: {'Да' if session.is_expensive else 'Нет'}")

def demo_aggregate_functions():
    """Демонстрация агрегирующих функций"""
    print_header("5. АГРЕГИРУЮЩИЕ ФУНКЦИИ")
    
    print_subheader("5.1 Базовые агрегирующие функции")
    
    # Статистика по ценам
    price_stats = PhotoSession.objects.aggregate(
        total_sessions=Count('id'),
        avg_price=Avg('price'),
        max_price=Max('price'),
        min_price=Min('price'),
        total_revenue=Sum('price')
    )
    
    print("Статистика по ценам фотосессий:")
    print(f"  Всего фотосессий: {price_stats['total_sessions']}")
    print(f"  Средняя цена: {price_stats['avg_price']:.2f} ₽")
    print(f"  Максимальная цена: {price_stats['max_price']} ₽")
    print(f"  Минимальная цена: {price_stats['min_price']} ₽")
    print(f"  Общая выручка: {price_stats['total_revenue']} ₽")
    
    print_subheader("5.2 Агрегация по группам")
    
    # Статистика по типам фотосессий
    type_stats = PhotoSession.objects.values('session_type').annotate(
        count=Count('id'),
        avg_price=Avg('price'),
        total_revenue=Sum('price')
    ).order_by('-total_revenue')
    
    print("Статистика по типам фотосессий:")
    for stat in type_stats:
        print(f"  {stat['session_type']}: {stat['count']} шт., "
              f"ср. цена {stat['avg_price']:.2f} ₽, "
              f"выручка {stat['total_revenue']} ₽")
    
    print_subheader("5.3 Агрегация со связанными моделями")
    
    # Статистика по клиентам
    client_stats = Client.objects.annotate(
        session_count=Count('photo_sessions'),
        total_spent=Sum('photo_sessions__price')
    ).filter(session_count__gt=0).order_by('-total_spent')
    
    print("Статистика по клиентам:")
    for client in client_stats:
        print(f"  {client.full_name}: {client.session_count} сессий, "
              f"потрачено {client.total_spent or 0} ₽")

def demo_database_functions():
    """Демонстрация вычислений на стороне СУБД"""
    print_header("6. ВЫЧИСЛЕНИЯ НА СТОРОНЕ СУБД")
    
    print_subheader("6.1 Функции работы со строками")
    
    # Работа с длиной строк
    sessions_with_length = PhotoSession.objects.annotate(
        title_length=Length('title'),
        title_upper=Upper('title'),
        title_lower=Lower('title')
    )
    
    print("Работа со строками:")
    for session in sessions_with_length[:3]:
        print(f"  Оригинал: {session.title}")
        print(f"  Длина: {session.title_length} символов")
        print(f"  Верхний регистр: {session.title_upper}")
        print(f"  Нижний регистр: {session.title_lower}")
        print()
    
    print_subheader("6.2 Функции работы с датами")
    
    # Извлечение частей даты
    sessions_with_date_parts = PhotoSession.objects.annotate(
        created_year=Extract('created_at', 'year'),
        created_month=Extract('created_at', 'month'),
        created_day=Extract('created_at', 'day')
    )
    
    print("Работа с датами:")
    for session in sessions_with_date_parts[:3]:
        print(f"  {session.title}")
        print(f"  Создана: {session.created_year}-{session.created_month:02d}-{session.created_day:02d}")
    
    # Группировка по месяцам
    monthly_stats = PhotoSession.objects.annotate(
        month=Extract('created_at', 'month')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    print("\nКоличество фотосессий по месяцам:")
    month_names = {
        1: 'Январь', 2: 'Февраль', 3: 'Март', 4: 'Апрель',
        5: 'Май', 6: 'Июнь', 7: 'Июль', 8: 'Август',
        9: 'Сентябрь', 10: 'Октябрь', 11: 'Ноябрь', 12: 'Декабрь'
    }
    for stat in monthly_stats:
        month_name = month_names.get(stat['month'], f"Месяц {stat['month']}")
        print(f"  {month_name}: {stat['count']} фотосессий")
    
    print_subheader("6.3 Усечение дат (Trunc)")
    
    # Группировка по дням
    daily_stats = PhotoSession.objects.annotate(
        date=Trunc('created_at', 'day')
    ).values('date').annotate(
        count=Count('id')
    ).order_by('date')
    
    print("Количество фотосессий по дням:")
    for stat in daily_stats:
        print(f"  {stat['date'].strftime('%Y-%m-%d')}: {stat['count']} фотосессий")

def demo_complex_queries():
    """Демонстрация сложных запросов"""
    print_header("7. СЛОЖНЫЕ ЗАПРОСЫ")
    
    print_subheader("7.1 Подзапросы и связанные объекты")
    
    # Клиенты с самыми дорогими фотосессиями
    expensive_clients = Client.objects.annotate(
        max_session_price=Max('photo_sessions__price')
    ).filter(
        max_session_price__gt=15000
    ).order_by('-max_session_price')
    
    print("Клиенты с дорогими фотосессиями:")
    for client in expensive_clients:
        print(f"  {client.full_name}: макс. цена {client.max_session_price} ₽")
    
    print_subheader("7.2 Условная агрегация")
    
    # Статистика по статусам
    status_breakdown = PhotoSession.objects.aggregate(
        total=Count('id'),
        completed=Count('id', filter=Q(status=PhotoSessionStatus.COMPLETED)),
        in_progress=Count('id', filter=Q(status=PhotoSessionStatus.IN_PROGRESS)),
        planned=Count('id', filter=Q(status=PhotoSessionStatus.PLANNED))
    )
    
    print("Разбивка по статусам:")
    print(f"  Всего: {status_breakdown['total']}")
    print(f"  Завершено: {status_breakdown['completed']}")
    print(f"  В процессе: {status_breakdown['in_progress']}")
    print(f"  Запланировано: {status_breakdown['planned']}")
    
    print_subheader("7.3 Работа с тегами (Many-to-Many)")
    
    # Популярные теги
    popular_tags = Tag.objects.annotate(
        usage_count=Count('photo_sessions')
    ).filter(usage_count__gt=0).order_by('-usage_count')
    
    print("Популярные теги:")
    for tag in popular_tags[:5]:
        print(f"  {tag.name}: используется в {tag.usage_count} фотосессиях")
    
    # Фотосессии с несколькими тегами
    sessions_with_multiple_tags = PhotoSession.objects.annotate(
        tag_count=Count('tags')
    ).filter(tag_count__gt=1).order_by('-tag_count')
    
    print(f"\nФотосессии с несколькими тегами: {sessions_with_multiple_tags.count()}")
    for session in sessions_with_multiple_tags[:3]:
        tags_list = list(session.tags.values_list('name', flat=True))
        print(f"  {session.title}: {tags_list} ({session.tag_count} тегов)")

def main():
    """Основная функция демонстрации"""
    print("ДЕМОНСТРАЦИЯ ORM-ФУНКЦИЙ DJANGO")
    print("Выполняется демонстрация различных возможностей Django ORM")
    
    try:
        demo_basic_query_methods()
        demo_q_objects()
        demo_f_objects()
        demo_values_and_annotations()
        demo_aggregate_functions()
        demo_database_functions()
        demo_complex_queries()
        
        print_header("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
        print("Все функции ORM успешно продемонстрированы!")
        
    except Exception as e:
        print(f"Ошибка при выполнении демонстрации: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
