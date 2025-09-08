from django.core.management.base import BaseCommand
from MainApp.models import PhotoSession, PhotoSessionType, PhotoSessionStatus


class Command(BaseCommand):
    help = 'Проверяет и отображает данные в базе данных'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('=== Проверка базы данных ===')
        )
        
        # Общая статистика
        total_count = PhotoSession.objects.count()
        self.stdout.write(f'\nВсего фотосессий в БД: {total_count}')
        
        if total_count == 0:
            self.stdout.write(self.style.WARNING('База данных пуста'))
            return
        
        # Статистика по типам
        self.stdout.write('\n--- Статистика по типам ---')
        for session_type in PhotoSessionType:
            count = PhotoSession.objects.by_type(session_type).count()
            self.stdout.write(f'{session_type.label}: {count} сессий')
        
        # Статистика по статусам
        self.stdout.write('\n--- Статистика по статусам ---')
        for status in PhotoSessionStatus:
            count = PhotoSession.objects.filter(status=status).count()
            self.stdout.write(f'{status.label}: {count} сессий')
        
        # Дополнительная статистика
        self.stdout.write('\n--- Дополнительная статистика ---')
        self.stdout.write(f'Активных сессий: {PhotoSession.objects.active().count()}')
        self.stdout.write(f'Завершенных сессий: {PhotoSession.objects.completed().count()}')
        self.stdout.write(f'В процессе: {PhotoSession.objects.in_progress().count()}')
        self.stdout.write(f'Рекомендуемых: {PhotoSession.objects.filter(is_featured=True).count()}')
        
        # Ценовая статистика
        if total_count > 0:
            from django.db.models import Min, Max, Avg
            price_stats = PhotoSession.objects.aggregate(
                min_price=Min('price'),
                max_price=Max('price'),
                avg_price=Avg('price')
            )
            self.stdout.write('\n--- Ценовая статистика ---')
            self.stdout.write(f'Минимальная цена: {price_stats["min_price"]} руб.')
            self.stdout.write(f'Максимальная цена: {price_stats["max_price"]} руб.')
            self.stdout.write(f'Средняя цена: {price_stats["avg_price"]:.2f} руб.')
        
        # Все записи
        self.stdout.write('\n--- Все записи в таблице ---')
        for session in PhotoSession.objects.all():
            self.stdout.write(
                f'\nID: {session.id} | Slug: {session.slug}\n'
                f'Название: {session.title}\n'
                f'Тип: {session.get_session_type_display()}\n'
                f'Статус: {session.get_status_display()}\n'
                f'Цена: {session.price} руб.\n'
                f'Фотограф: {session.photographer_name}\n'
                f'Создана: {session.created_at.strftime("%d.%m.%Y %H:%M")}\n'
                f'{"-" * 60}'
            )
