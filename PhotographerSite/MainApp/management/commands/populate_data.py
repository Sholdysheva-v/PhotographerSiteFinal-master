from django.core.management.base import BaseCommand
from MainApp.models import PhotoSession, PhotoSessionType, PhotoSessionStatus
from decimal import Decimal


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными для фотосессий'

    def handle(self, *args, **options):
        """Основной метод выполнения команды"""
        self.stdout.write(self.style.SUCCESS('Начинаю заполнение базы данных...'))
        
        # Очищаем существующие данные
        PhotoSession.objects.all().delete()
        self.stdout.write('Очистили старые данные.')
        
        # Создаем тестовые фотосессии
        photo_sessions = [
            {
                'title': 'Романтическая фотосессия в парке',
                'description': 'Красивая фотосессия для влюбленных в живописном парке. Включает в себя съемку на природе с естественным освещением.',
                'session_type': PhotoSessionType.PORTRAIT,
                'status': PhotoSessionStatus.COMPLETED,
                'price': Decimal('5000.00'),
                'duration_hours': 2,
                'location': 'Центральный парк, г. Новосибирск',
                'photographer_name': 'Анна Иванова',
                'is_featured': True,
            },
            {
                'title': 'Съемка домашнего питомца',
                'description': 'Профессиональная фотосъемка вашего любимого питомца в студии или на природе.',
                'session_type': PhotoSessionType.PET,
                'status': PhotoSessionStatus.PROCESSING,
                'price': Decimal('4000.00'),
                'duration_hours': 1,
                'location': 'Студия "ФотоПет", ул. Красный проспект, 25',
                'photographer_name': 'Михаил Петров',
                'is_featured': True,
            },
            {
                'title': 'Закат над Обью',
                'description': 'Завораживающая ландшафтная съемка заката над рекой Обь с видом на мосты.',
                'session_type': PhotoSessionType.LANDSCAPE,
                'status': PhotoSessionStatus.COMPLETED,
                'price': Decimal('3500.00'),
                'duration_hours': 3,
                'location': 'Набережная реки Обь',
                'photographer_name': 'Елена Сидорова',
                'is_featured': True,
            },
            {
                'title': 'Предметная съемка ювелирных изделий',
                'description': 'Профессиональная предметная съемка украшений для каталога или интернет-магазина.',
                'session_type': PhotoSessionType.PRODUCT,
                'status': PhotoSessionStatus.PLANNED,
                'price': Decimal('6000.00'),
                'duration_hours': 4,
                'location': 'Студия предметной съемки, ул. Ленина, 15',
                'photographer_name': 'Дмитрий Козлов',
                'is_featured': False,
            },
            {
                'title': 'Свадебная церемония в загородном доме',
                'description': 'Полная свадебная съемка включая церемонию, банкет и прогулку. Репортажная и постановочная съемка.',
                'session_type': PhotoSessionType.WEDDING,
                'status': PhotoSessionStatus.IN_PROGRESS,
                'price': Decimal('25000.00'),
                'duration_hours': 8,
                'location': 'Загородный комплекс "Березки"',
                'photographer_name': 'Анна Иванова',
                'is_featured': False,
            },
            {
                'title': 'Корпоративное мероприятие IT-компании',
                'description': 'Событийная съемка корпоративного мероприятия с командообразующими активностями.',
                'session_type': PhotoSessionType.EVENT,
                'status': PhotoSessionStatus.PLANNED,
                'price': Decimal('15000.00'),
                'duration_hours': 6,
                'location': 'Конференц-зал "Технопарк"',
                'photographer_name': 'Михаил Петров',
                'is_featured': False,
            },
            {
                'title': 'Семейная фотосессия на даче',
                'description': 'Уютная семейная фотосъемка на загородной даче с детьми и домашними животными.',
                'session_type': PhotoSessionType.PORTRAIT,
                'status': PhotoSessionStatus.PROCESSING,
                'price': Decimal('7000.00'),
                'duration_hours': 3,
                'location': 'Дачный поселок "Солнечный"',
                'photographer_name': 'Елена Сидорова',
                'is_featured': True,
            },
        ]
        
        created_count = 0
        for session_data in photo_sessions:
            photo_session = PhotoSession.objects.create(**session_data)
            created_count += 1
            self.stdout.write(
                f'Создана фотосессия: {photo_session.title} (slug: {photo_session.slug})'
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Успешно создано {created_count} фотосессий!'
            )
        )
        
        # Выводим статистику
        self.stdout.write('\n--- Статистика ---')
        for session_type in PhotoSessionType:
            count = PhotoSession.objects.by_type(session_type).count()
            self.stdout.write(f'{session_type.label}: {count} сессий')
        
        self.stdout.write(f'\nВсего активных сессий: {PhotoSession.objects.active().count()}')
        self.stdout.write(f'Завершенных сессий: {PhotoSession.objects.completed().count()}')
        self.stdout.write(f'В процессе: {PhotoSession.objects.in_progress().count()}')
