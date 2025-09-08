from django.core.management.base import BaseCommand, CommandError
from MainApp.models import PhotoSession, PhotoSessionType, PhotoSessionStatus
from decimal import Decimal


class Command(BaseCommand):
    help = 'Создает новую фотосессию (интерактивный режим)'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('=== Создание новой фотосессии ===')
        )
        
        try:
            # Получаем данные от пользователя
            title = input('Введите название фотосессии: ').strip()
            if not title:
                raise CommandError('Название не может быть пустым')
            
            description = input('Введите описание фотосессии: ').strip()
            if not description:
                raise CommandError('Описание не может быть пустым')
            
            # Показываем доступные типы фотосессий
            self.stdout.write('\nДоступные типы фотосессий:')
            for i, choice in enumerate(PhotoSessionType.choices, 1):
                self.stdout.write(f'{i}. {choice[1]} ({choice[0]})')
            
            while True:
                try:
                    type_choice = int(input('Выберите тип фотосессии (номер): ')) - 1
                    session_type = PhotoSessionType.choices[type_choice][0]
                    break
                except (ValueError, IndexError):
                    self.stdout.write(self.style.ERROR('Неверный выбор. Попробуйте снова.'))
            
            # Получаем цену
            while True:
                try:
                    price = Decimal(input('Введите цену (руб.): '))
                    if price < 0:
                        raise ValueError('Цена не может быть отрицательной')
                    break
                except ValueError as e:
                    self.stdout.write(self.style.ERROR(f'Неверная цена: {e}. Попробуйте снова.'))
            
            # Получаем длительность
            while True:
                try:
                    duration = int(input('Введите длительность (часы): '))
                    if duration < 1:
                        raise ValueError('Длительность должна быть больше 0')
                    break
                except ValueError as e:
                    self.stdout.write(self.style.ERROR(f'Неверная длительность: {e}. Попробуйте снова.'))
            
            location = input('Введите место проведения: ').strip()
            if not location:
                raise CommandError('Место проведения не может быть пустым')
            
            photographer_name = input('Введите имя фотографа: ').strip()
            if not photographer_name:
                raise CommandError('Имя фотографа не может быть пустым')
            
            # Показываем доступные статусы
            self.stdout.write('\nДоступные статусы:')
            for i, choice in enumerate(PhotoSessionStatus.choices, 1):
                self.stdout.write(f'{i}. {choice[1]} ({choice[0]})')
            
            while True:
                try:
                    status_choice = int(input('Выберите статус (номер, по умолчанию 1): ') or '1') - 1
                    status = PhotoSessionStatus.choices[status_choice][0]
                    break
                except (ValueError, IndexError):
                    self.stdout.write(self.style.ERROR('Неверный выбор. Попробуйте снова.'))
            
            # Спрашиваем про рекомендуемую
            is_featured_input = input('Сделать рекомендуемой? (y/n, по умолчанию n): ').lower()
            is_featured = is_featured_input in ['y', 'yes', 'да', 'д']
            
            # Создаем фотосессию
            photo_session = PhotoSession.objects.create(
                title=title,
                description=description,
                session_type=session_type,
                status=status,
                price=price,
                duration_hours=duration,
                location=location,
                photographer_name=photographer_name,
                is_featured=is_featured
            )

            
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nОперация отменена пользователем'))
        except Exception as e:
            raise CommandError(f'Ошибка при создании фотосессии: {e}')
