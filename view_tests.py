# Скрипты для тестирования представлений в Django shell
# Для запуска: python manage.py shell
# После запуска shell выполнить: exec(open('view_tests.py', encoding='utf-8').read())

import os
import django

# Настройка Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PhotographerSite.settings')
django.setup()

from django.test import RequestFactory, Client as TestClient
from MainApp.views import (
    index, photo_sessions_list, photo_session_detail,
    statistics_view, tag_list, client_dashboard
)
from MainApp.models import PhotoSession, Client, Tag
from pprint import pprint
from django.template import Context, Template
from django.template.loader import get_template

# Создаем клиент для тестирования
client = TestClient()
factory = RequestFactory()


general_stats = PhotoSession.objects.aggregate(
    total_sessions=Count('id'),
    avg_price=Avg('price'),
    total_revenue=Sum('price'),
    max_price=Max('price'),
    min_price=Min('price')
)

def call_view_and_extract_context(view_func, url, **kwargs):
    """Функция для вызова view и извлечения контекста через перехват render"""
    context_data = {}
    
    # Перехватываем вызов render
    original_render = django.shortcuts.render
    
    def capture_render(request, template_name, context=None, *args, **kwargs):
        nonlocal context_data
        if context:
            context_data.update(context)
        # Возвращаем пустой HttpResponse вместо рендеринга шаблона
        from django.http import HttpResponse
        return HttpResponse("Test response")
    
    import django.shortcuts
    django.shortcuts.render = capture_render
    
    try:
        request = factory.get(url)
        response = view_func(request, **kwargs)
    except Exception as e:
        print(f"Ошибка при вызове view: {e}")
        context_data = {'error': str(e)}
    finally:
        django.shortcuts.render = original_render
    
    return context_data

def test_index_view():
    print("\n=== Тестирование index view ===")
    context = call_view_and_extract_context(index, '/')
    print("Контекст index view:")
    pprint(context)
    print(f"Количество featured sessions: {len(context.get('featured_sessions', []))}")
    print(f"Количество popular tags: {len(context.get('popular_tags', []))}")

def test_photo_sessions_list():
    print("\n=== Тестирование photo_sessions_list view ===")
    # Тест без параметров
    context = call_view_and_extract_context(photo_sessions_list, '/sessions/')
    print("\nКонтекст photo_sessions_list (без фильтров):")
    pprint(context)
    
    # Тест с параметрами фильтрации
    context_sorted = call_view_and_extract_context(photo_sessions_list, '/sessions/?sort=price_desc')
    print("\nКонтекст photo_sessions_list (с сортировкой по цене):")
    sessions = context_sorted.get('sessions', [])
    pprint({
        'current_sort': context_sorted.get('current_sort'),
        'sessions_count': len(sessions),
        'price_with_tax_example': next(iter(sessions)).price_with_tax if sessions else None
    })

def test_statistics_view():
    print("\n=== Тестирование statistics_view ===")
    context = call_view_and_extract_context(statistics_view, '/statistics/')
    print("\nОбщая статистика:")
    pprint(context.get('general_stats', {}))
    print("\nТоп клиенты:")
    for client in context.get('top_clients', []):
        print(f"Клиент {client.id}: {client.client_status}, "
              f"Потрачено: {client.total_spent}, "
              f"Среднее за сессию: {client.avg_spent_per_session}")

def test_client_dashboard():
    print("\n=== Тестирование client_dashboard view ===")
    # Берем первого клиента из базы
    client_obj = Client.objects.first()
    if client_obj:
        context = call_view_and_extract_context(client_dashboard, f'/client/{client_obj.id}/', client_id=client_obj.id)
        print(f"\nСтатистика для клиента {client_obj.id}:")
        pprint(context.get('client_stats', {}))
        print(f"Количество последних сессий: {len(context.get('recent_sessions', []))}")
    else:
        print("Клиенты не найдены в базе данных")

def test_tag_list():
    print("\n=== Тестирование tag_list view ===")
    context = call_view_and_extract_context(tag_list, '/tags/')
    print("\nСтатистика тегов:")
    for tag in context.get('tags', []):
        print(f"Тег: {tag.name}, "
              f"Количество сессий: {tag.session_count}, "
              f"Средняя цена: {tag.avg_session_price}")

def run_all_tests():
    """Запуск всех тестов"""
    test_index_view()
    test_photo_sessions_list()
    test_statistics_view()
    test_client_dashboard()
    test_tag_list()

# Запуск всех тестов
if __name__ == '__main__':
    run_all_tests()
