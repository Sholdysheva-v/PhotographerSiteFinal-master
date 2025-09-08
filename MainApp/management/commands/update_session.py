from django.core.management.base import BaseCommand, CommandError
from MainApp.models import PhotoSession, PhotoSessionType, PhotoSessionStatus
from decimal import Decimal


class Command(BaseCommand):
    help = 'Обновляет существующую фотосессию (интерактивный режим)'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('=== Обновление фотосессии ===')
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
                    f'ID: {session.id} | {session.title} | {session.get_session_type_display()}'
                )
            
            # Находим фотосессию
            while True:
                try:
                    session_id = int(input('\nВведите ID фотосессии для обновления: '))
                    photo_session = PhotoSession.objects.get(id=session_id)
                    break
                except ValueError:
                    self.stdout.write(self.style.ERROR('ID должен быть числом'))
                except PhotoSession.DoesNotExist:
                    self.stdout.write(self.style.ERROR(f'Фотосессия с ID {session_id} не найдена'))
            
            # Показываем текущие данные
            self.stdout.write(
                f'\nТекущие данные фотосессии:\n'
                f'Название: {photo_session.title}\n'
                f'Описание: {photo_session.description[:100]}...\n'
                f'Тип: {photo_session.get_session_type_display()}\n'
                f'Статус: {photo_session.get_status_display()}\n'
                f'Цена: {photo_session.price} руб.\n'
                f'Длительность: {photo_session.duration_hours} ч.\n'
                f'Место: {photo_session.location}\n'
                f'Фотограф: {photo_session.photographer_name}'
            )
            
            updated_fields = []
            
            # Обновление названия
            new_title = input(f'\nНовое название (текущее: "{photo_session.title}", Enter для пропуска): ').strip()
            if new_title:
                photo_session.title = new_title
                photo_session.slug = ''  # Пересоздать slug
                updated_fields.append('название')
            
            # Обновление описания
            new_description = input(f'Новое описание (Enter для пропуска): ').strip()
            if new_description:
                photo_session.description = new_description
                updated_fields.append('описание')
            
            # Обновление типа
            update_type = input('Обновить тип фотосессии? (y/n): ').lower()
            if update_type in ['y', 'yes', 'да', 'д']:
                self.stdout.write('\nДоступные типы:')
                for i, choice in enumerate(PhotoSessionType.choices, 1):
                    marker = ' (CURRENT)' if choice[0] == photo_session.session_type else ''
                    self.stdout.write(f'{i}. {choice[1]} ({choice[0]}){marker}')
                
                while True:
                    try:
                        type_choice = int(input('Выберите новый тип (номер): ')) - 1
                        new_session_type = PhotoSessionType.choices[type_choice][0]
                        if new_session_type != photo_session.session_type:
                            photo_session.session_type = new_session_type
                            updated_fields.append('тип')
                        break
                    except (ValueError, IndexError):
                        self.stdout.write(self.style.ERROR('Неверный выбор'))
            
            # Обновление статуса
            update_status = input('Обновить статус? (y/n): ').lower()
            if update_status in ['y', 'yes', 'да', 'д']:
                self.stdout.write('\nДоступные статусы:')
                for i, choice in enumerate(PhotoSessionStatus.choices, 1):
                    marker = ' (CURRENT)' if choice[0] == photo_session.status else ''
                    self.stdout.write(f'{i}. {choice[1]} ({choice[0]}){marker}')
                
                while True:
                    try:
                        status_choice = int(input('Выберите новый статус (номер): ')) - 1
                        new_status = PhotoSessionStatus.choices[status_choice][0]
                        if new_status != photo_session.status:
                            photo_session.status = new_status
                            updated_fields.append('статус')
                        break
                    except (ValueError, IndexError):
                        self.stdout.write(self.style.ERROR('Неверный выбор'))
            
            # Обновление цены
            new_price_input = input(f'Новая цена (текущая: {photo_session.price} руб., Enter для пропуска): ').strip()
            if new_price_input:
                try:
                    new_price = Decimal(new_price_input)
                    if new_price >= 0:
                        photo_session.price = new_price
                        updated_fields.append('цена')
                    else:
                        self.stdout.write(self.style.ERROR('Цена не может быть отрицательной'))
                except ValueError:
                    self.stdout.write(self.style.ERROR('Неверная цена'))
            
            # Обновление места
            new_location = input(f'Новое место (текущее: "{photo_session.location}", Enter для пропуска): ').strip()
            if new_location:
                photo_session.location = new_location
                updated_fields.append('место')
            
            # Обновление фотографа
            new_photographer = input(f'Новый фотограф (текущий: "{photo_session.photographer_name}", Enter для пропуска): ').strip()
            if new_photographer:
                photo_session.photographer_name = new_photographer
                updated_fields.append('фотограф')
            
            # Обновление статуса рекомендуемой
            current_featured = 'Да' if photo_session.is_featured else 'Нет'
            featured_input = input(f'Рекомендуемая (текущее: {current_featured}, y/n/Enter для пропуска): ').lower()
            if featured_input in ['y', 'yes', 'да', 'д']:
                if not photo_session.is_featured:
                    photo_session.is_featured = True
                    updated_fields.append('рекомендуемая (установлено)')
            elif featured_input in ['n', 'no', 'нет', 'н']:
                if photo_session.is_featured:
                    photo_session.is_featured = False
                    updated_fields.append('рекомендуемая (снято)')
            
            # Сохраняем изменения
            if updated_fields:
                photo_session.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\n✓ Фотосессия обновлена!\n'
                        f'ID: {photo_session.id}\n'
                        f'Обновленные поля: {", ".join(updated_fields)}\n'
                        f'Новые значения:\n'
                        f'  Название: {photo_session.title}\n'
                        f'  Статус: {photo_session.get_status_display()}\n'
                        f'  Цена: {photo_session.price} руб.'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING('Никаких изменений не было сделано')
                )
                
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nОперация отменена пользователем'))
        except Exception as e:
            raise CommandError(f'Ошибка при обновлении фотосессии: {e}')
