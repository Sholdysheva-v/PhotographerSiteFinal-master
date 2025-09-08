from django.core.management.base import BaseCommand, CommandError
from MainApp.models import PhotoSession


class Command(BaseCommand):
    help = 'Удаляет фотосессию (интерактивный режим)'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('=== Удаление фотосессии ===')
        )
        
        try:
            # Показываем список всех фотосессий
            sessions = PhotoSession.objects.all()[:10]
            
            if not sessions.exists():
                self.stdout.write(self.style.WARNING('В базе данных нет фотосессий'))
                return
            
            self.stdout.write('\nДоступные фотосессии:')
            for session in sessions:
                self.stdout.write(
                    f'ID: {session.id} | {session.title} | {session.get_session_type_display()} | {session.get_status_display()}'
                )
            
            # Находим фотосессию для удаления
            while True:
                try:
                    session_id = int(input('\nВведите ID фотосессии для удаления: '))
                    photo_session = PhotoSession.objects.get(id=session_id)
                    break
                except ValueError:
                    self.stdout.write(self.style.ERROR('ID должен быть числом'))
                except PhotoSession.DoesNotExist:
                    self.stdout.write(self.style.ERROR(f'Фотосессия с ID {session_id} не найдена'))
            
            # Показываем информацию о фотосессии
            self.stdout.write(
                f'\n--- Информация о фотосессии для удаления ---\n'
                f'ID: {photo_session.id}\n'
                f'Название: {photo_session.title}\n'
                f'Тип: {photo_session.get_session_type_display()}\n'
                f'Статус: {photo_session.get_status_display()}\n'
                f'Цена: {photo_session.price} руб.\n'
                f'Фотограф: {photo_session.photographer_name}'
            )
            
            # Подтверждение удаления
            confirmation = input('\nВы уверены, что хотите удалить эту фотосессию? (yes/no): ').lower()
            
            if confirmation in ['yes', 'y', 'да', 'д']:
                session_title = photo_session.title
                session_id = photo_session.id
                photo_session.delete()
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\n✓ Фотосессия успешно удалена!\n'
                        f'ID: {session_id}\n'
                        f'Название: "{session_title}"'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING('Удаление отменено')
                )
                
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nОперация отменена пользователем'))
        except Exception as e:
            raise CommandError(f'Ошибка при удалении фотосессии: {e}')
