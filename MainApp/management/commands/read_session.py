from django.core.management.base import BaseCommand, CommandError
from MainApp.models import PhotoSession


class Command(BaseCommand):
    help = 'Показывает подробную информацию о фотосессии (интерактивный режим)'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('=== Просмотр фотосессии ===')
        )
        
        try:
            # Показываем список всех фотосессий
            sessions = PhotoSession.objects.all()[:10]  # Показываем первые 10
            
            if not sessions.exists():
                self.stdout.write(self.style.WARNING('В базе данных нет фотосессий'))
                return
            
            self.stdout.write('\nДоступные фотосессии:')
            for session in sessions:
                self.stdout.write(
                    f'ID: {session.id} | {session.title} | {session.get_session_type_display()}'
                )
            
            # Способ поиска
            search_method = input('\nКак искать? (1 - по ID, 2 - по slug): ').strip()
            
            if search_method == '1':
                while True:
                    try:
                        session_id = int(input('Введите ID фотосессии: '))
                        photo_session = PhotoSession.objects.get(id=session_id)
                        break
                    except ValueError:
                        self.stdout.write(self.style.ERROR('ID должен быть числом'))
                    except PhotoSession.DoesNotExist:
                        self.stdout.write(self.style.ERROR(f'Фотосессия с ID {session_id} не найдена'))
            
            elif search_method == '2':
                slug = input('Введите slug фотосессии: ').strip()
                try:
                    photo_session = PhotoSession.objects.get(slug=slug)
                except PhotoSession.DoesNotExist:
                    raise CommandError(f'Фотосессия с slug "{slug}" не найдена')
            
            else:
                raise CommandError('Неверный способ поиска')
            
            # Показываем информацию
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n--- Информация о фотосессии ---\n'
                    f'ID: {photo_session.id}\n'
                    f'Название: {photo_session.title}\n'
                    f'Slug: {photo_session.slug}\n'
                    f'Описание: {photo_session.description}\n'
                    f'Тип: {photo_session.get_session_type_display()}\n'
                    f'Статус: {photo_session.get_status_display()}\n'
                    f'Цена: {photo_session.price} руб.\n'
                    f'Длительность: {photo_session.duration_hours} ч.\n'
                    f'Место: {photo_session.location}\n'
                    f'Фотограф: {photo_session.photographer_name}\n'
                    f'Рекомендуемая: {"Да" if photo_session.is_featured else "Нет"}\n'
                    f'Создана: {photo_session.created_at.strftime("%d.%m.%Y %H:%M")}\n'
                    f'Обновлена: {photo_session.updated_at.strftime("%d.%m.%Y %H:%M")}'
                )
            )
            
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nОперация отменена пользователем'))
        except Exception as e:
            raise CommandError(f'Ошибка при получении фотосессии: {e}')
