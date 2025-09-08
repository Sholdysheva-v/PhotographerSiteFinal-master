from django.core.management.base import BaseCommand, CommandError
from MainApp.models import PhotoSession


class Command(BaseCommand):
    help = 'Сортирует и отображает фотосессии по различным критериям (интерактивный режим)'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('=== Сортировка фотосессий ===')
        )
        
        try:
            # Проверяем наличие данных
            total_sessions = PhotoSession.objects.count()
            if total_sessions == 0:
                self.stdout.write(self.style.WARNING('В базе данных нет фотосессий'))
                return
            
            self.stdout.write(f'Всего фотосессий в базе: {total_sessions}')
            
            # Выбираем критерий сортировки
            self.stdout.write('\nДоступные критерии сортировки:')
            self.stdout.write('1. По дате создания (новые первыми)')
            self.stdout.write('2. По дате создания (старые первыми)')
            self.stdout.write('3. По цене (по возрастанию)')
            self.stdout.write('4. По цене (по убыванию)')
            self.stdout.write('5. По названию (А-Я)')
            self.stdout.write('6. По названию (Я-А)')
            self.stdout.write('7. По длительности (по возрастанию)')
            self.stdout.write('8. По длительности (по убыванию)')
            
            while True:
                try:
                    sort_choice = int(input('\nВыберите критерий сортировки (1-8): '))
                    if 1 <= sort_choice <= 8:
                        break
                    else:
                        self.stdout.write(self.style.ERROR('Выберите число от 1 до 8'))
                except ValueError:
                    self.stdout.write(self.style.ERROR('Введите корректное число'))
            
            # Применяем сортировку
            if sort_choice == 1:
                sorted_sessions = PhotoSession.objects.order_by('-created_at')
                sort_name = 'по дате создания (новые первыми)'
            elif sort_choice == 2:
                sorted_sessions = PhotoSession.objects.order_by('created_at')
                sort_name = 'по дате создания (старые первыми)'
            elif sort_choice == 3:
                sorted_sessions = PhotoSession.objects.order_by('price')
                sort_name = 'по цене (по возрастанию)'
            elif sort_choice == 4:
                sorted_sessions = PhotoSession.objects.order_by('-price')
                sort_name = 'по цене (по убыванию)'
            elif sort_choice == 5:
                sorted_sessions = PhotoSession.objects.order_by('title')
                sort_name = 'по названию (А-Я)'
            elif sort_choice == 6:
                sorted_sessions = PhotoSession.objects.order_by('-title')
                sort_name = 'по названию (Я-А)'
            elif sort_choice == 7:
                sorted_sessions = PhotoSession.objects.order_by('duration_hours')
                sort_name = 'по длительности (по возрастанию)'
            elif sort_choice == 8:
                sorted_sessions = PhotoSession.objects.order_by('-duration_hours')
                sort_name = 'по длительности (по убыванию)'
            
            # Показываем отсортированные результаты
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n--- Отсортированные фотосессии ---\n'
                    f'Сортировка: {sort_name}\n'
                    f'Всего записей: {sorted_sessions.count()}'
                )
            )
            
            self.stdout.write('\nСписок фотосессий:')
            for i, session in enumerate(sorted_sessions, 1):
                self.stdout.write(
                    f'\n{i}. ID: {session.id}\n'
                    f'   Название: {session.title}\n'
                    f'   Тип: {session.get_session_type_display()}\n'
                    f'   Статус: {session.get_status_display()}\n'
                    f'   Цена: {session.price} руб.\n'
                    f'   Длительность: {session.duration_hours} ч.\n'
                    f'   Фотограф: {session.photographer_name}\n'
                    f'   Создана: {session.created_at.strftime("%d.%m.%Y %H:%M")}\n'
                    f'   {"-" * 50}'
                )
                
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nОперация отменена пользователем'))
        except Exception as e:
            raise CommandError(f'Ошибка при сортировке фотосессий: {e}')
