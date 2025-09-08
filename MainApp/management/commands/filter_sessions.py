from django.core.management.base import BaseCommand, CommandError
from MainApp.models import PhotoSession, PhotoSessionType, PhotoSessionStatus
from decimal import Decimal


class Command(BaseCommand):
    help = 'Фильтрует фотосессии по различным критериям (интерактивный режим)'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('=== Фильтрация фотосессий ===')
        )
        
        try:
            # Проверяем наличие данных
            total_sessions = PhotoSession.objects.count()
            if total_sessions == 0:
                self.stdout.write(self.style.WARNING('В базе данных нет фотосессий'))
                return
            
            self.stdout.write(f'Всего фотосессий в базе: {total_sessions}')
            
            # Выбираем критерий фильтрации
            self.stdout.write('\nДоступные критерии фильтрации:')
            self.stdout.write('1. По типу фотосессии')
            self.stdout.write('2. По статусу')
            self.stdout.write('3. По диапазону цен')
            self.stdout.write('4. По фотографу')
            self.stdout.write('5. Только рекомендуемые')
            self.stdout.write('6. Только активные (не отмененные)')
            
            while True:
                try:
                    filter_choice = int(input('\nВыберите критерий фильтрации (1-6): '))
                    if 1 <= filter_choice <= 6:
                        break
                    else:
                        self.stdout.write(self.style.ERROR('Выберите число от 1 до 6'))
                except ValueError:
                    self.stdout.write(self.style.ERROR('Введите корректное число'))
            
            # Применяем фильтр
            if filter_choice == 1:  # По типу
                self.stdout.write('\nДоступные типы фотосессий:')
                for i, choice in enumerate(PhotoSessionType.choices, 1):
                    count = PhotoSession.objects.by_type(choice[0]).count()
                    self.stdout.write(f'{i}. {choice[1]} ({choice[0]}) - {count} сессий')
                
                while True:
                    try:
                        type_choice = int(input('Выберите тип (номер): ')) - 1
                        session_type = PhotoSessionType.choices[type_choice][0]
                        filtered_sessions = PhotoSession.objects.by_type(session_type)
                        filter_name = f'тип "{PhotoSessionType.choices[type_choice][1]}"'
                        break
                    except (ValueError, IndexError):
                        self.stdout.write(self.style.ERROR('Неверный выбор'))
            
            elif filter_choice == 2:  # По статусу
                self.stdout.write('\nДоступные статусы:')
                for i, choice in enumerate(PhotoSessionStatus.choices, 1):
                    count = PhotoSession.objects.filter(status=choice[0]).count()
                    self.stdout.write(f'{i}. {choice[1]} ({choice[0]}) - {count} сессий')
                
                while True:
                    try:
                        status_choice = int(input('Выберите статус (номер): ')) - 1
                        status = PhotoSessionStatus.choices[status_choice][0]
                        filtered_sessions = PhotoSession.objects.filter(status=status)
                        filter_name = f'статус "{PhotoSessionStatus.choices[status_choice][1]}"'
                        break
                    except (ValueError, IndexError):
                        self.stdout.write(self.style.ERROR('Неверный выбор'))
            
            elif filter_choice == 3:  # По диапазону цен
                try:
                    min_price_input = input('Минимальная цена (Enter для пропуска): ').strip()
                    max_price_input = input('Максимальная цена (Enter для пропуска): ').strip()
                    
                    min_price = Decimal(min_price_input) if min_price_input else None
                    max_price = Decimal(max_price_input) if max_price_input else None
                    
                    filtered_sessions = PhotoSession.objects.by_price_range(min_price, max_price)
                    
                    price_range = []
                    if min_price:
                        price_range.append(f'от {min_price} руб.')
                    if max_price:
                        price_range.append(f'до {max_price} руб.')
                    
                    filter_name = f'цена {" ".join(price_range) if price_range else "любая"}'
                    
                except ValueError:
                    raise CommandError('Неверный формат цены')
            
            elif filter_choice == 4:  # По фотографу
                photographers = PhotoSession.objects.values_list('photographer_name', flat=True).distinct()
                self.stdout.write('\nДоступные фотографы:')
                for i, photographer in enumerate(photographers, 1):
                    count = PhotoSession.objects.filter(photographer_name=photographer).count()
                    self.stdout.write(f'{i}. {photographer} - {count} сессий')
                
                while True:
                    try:
                        photographer_choice = int(input('Выберите фотографа (номер): ')) - 1
                        photographer_name = list(photographers)[photographer_choice]
                        filtered_sessions = PhotoSession.objects.filter(photographer_name=photographer_name)
                        filter_name = f'фотограф "{photographer_name}"'
                        break
                    except (ValueError, IndexError):
                        self.stdout.write(self.style.ERROR('Неверный выбор'))
            
            elif filter_choice == 5:  # Только рекомендуемые
                filtered_sessions = PhotoSession.objects.filter(is_featured=True)
                filter_name = 'рекомендуемые'
            
            elif filter_choice == 6:  # Только активные
                filtered_sessions = PhotoSession.objects.active()
                filter_name = 'активные (не отмененные)'
            
            # Показываем результаты фильтрации
            count = filtered_sessions.count()
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n--- Результаты фильтрации ---\n'
                    f'Критерий: {filter_name}\n'
                    f'Найдено записей: {count}'
                )
            )
            
            if count > 0:
                self.stdout.write('\nНайденные фотосессии:')
                for session in filtered_sessions:
                    self.stdout.write(
                        f'\nID: {session.id}\n'
                        f'Название: {session.title}\n'
                        f'Тип: {session.get_session_type_display()}\n'
                        f'Статус: {session.get_status_display()}\n'
                        f'Цена: {session.price} руб.\n'
                        f'Фотограф: {session.photographer_name}\n'
                        f'Рекомендуемая: {"Да" if session.is_featured else "Нет"}\n'
                        f'Создана: {session.created_at.strftime("%d.%m.%Y %H:%M")}\n'
                        f'{"-" * 50}'
                    )
            else:
                self.stdout.write(self.style.WARNING('Фотосессии по указанному критерию не найдены'))
                
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nОперация отменена пользователем'))
        except Exception as e:
            raise CommandError(f'Ошибка при фильтрации фотосессий: {e}')
