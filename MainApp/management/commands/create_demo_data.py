from django.core.management.base import BaseCommand
from django.db import transaction
from datetime import date, datetime, timedelta
from decimal import Decimal
from MainApp.models import (
    PhotoSession, PhotoSessionType, PhotoSessionStatus,
    Tag, Client, Portfolio, Category, Photo, PhotoSessionPhoto
)


class Command(BaseCommand):
    help = 'Создает демонстрационные данные для тестирования функционала'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Удалить существующие данные перед созданием новых',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.clear_data()

        with transaction.atomic():
            self.create_tags()
            self.create_categories()
            self.create_clients()
            self.create_portfolios()
            self.create_photos()
            self.create_photo_sessions()
            self.create_relationships()

        self.stdout.write(
            self.style.SUCCESS('Демонстрационные данные успешно созданы!')
        )

    def clear_data(self):
        """Удаляет все существующие данные"""
        self.stdout.write('Удаление существующих данных...')
        PhotoSessionPhoto.objects.all().delete()
        PhotoSession.objects.all().delete()
        Photo.objects.all().delete()
        Portfolio.objects.all().delete()
        Client.objects.all().delete()
        Category.objects.all().delete()
        Tag.objects.all().delete()

    def create_tags(self):
        """Создает теги"""
        self.stdout.write('Создание тегов...')
        
        tags_data = [
            ('креатив', 'Креативные и необычные фотосессии'),
            ('природа', 'Съемка на природе и на открытом воздухе'),
            ('студия', 'Студийные фотосессии'),
            ('семья', 'Семейные фотосессии'),
            ('романтика', 'Романтические фотосессии для пар'),
            ('дети', 'Детские фотосессии'),
            ('бизнес', 'Бизнес-портреты и корпоративные фото'),
            ('мода', 'Модные фотосессии'),
            ('ретро', 'Фотосессии в ретро стиле'),
            ('черно-белое', 'Черно-белая фотография'),
            ('макияж', 'Фотосессии с профессиональным макияжем'),
            ('животные', 'Фотосессии с домашними животными'),
        ]

        for name, description in tags_data:
            Tag.objects.get_or_create(
                name=name,
                defaults={'description': description}
            )

    def create_categories(self):
        """Создает категории фотографий"""
        self.stdout.write('Создание категорий...')
        
        categories_data = [
            ('portraits', 'Портреты', 'Портретные фотографии'),
            ('landscapes', 'Пейзажи', 'Пейзажные фотографии'),
            ('events', 'События', 'Фотографии событий и мероприятий'),
            ('wedding', 'Свадьба', 'Свадебные фотографии'),
            ('family', 'Семья', 'Семейные фотографии'),
            ('business', 'Бизнес', 'Деловые и корпоративные фото'),
        ]

        for slug, name, description in categories_data:
            Category.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'description': description
                }
            )

    def create_clients(self):
        """Создает клиентов"""
        self.stdout.write('Создание клиентов...')
        
        clients_data = [
            ('Анна Петрова', 'anna.petrova@email.com', '+7 901 234-56-78', date(1990, 5, 15), False),
            ('Михаил Сидоров', 'mikhail.sidorov@email.com', '+7 902 345-67-89', date(1985, 3, 20), True),
            ('Елена Козлова', 'elena.kozlova@email.com', '+7 903 456-78-90', date(1992, 8, 10), False),
            ('Дмитрий Волков', 'dmitry.volkov@email.com', '+7 904 567-89-01', date(1988, 12, 5), True),
            ('Ольга Новикова', 'olga.novikova@email.com', '+7 905 678-90-12', date(1995, 1, 25), False),
            ('Андрей Морозов', 'andrey.morozov@email.com', '+7 906 789-01-23', date(1983, 7, 18), False),
        ]

        for full_name, email, phone, birth_date, is_vip in clients_data:
            Client.objects.get_or_create(
                email=email,
                defaults={
                    'full_name': full_name,
                    'phone': phone,
                    'birth_date': birth_date,
                    'is_vip': is_vip
                }
            )

    def create_portfolios(self):
        """Создает портфолио фотографов"""
        self.stdout.write('Создание портфолио...')
        
        portfolios_data = [
            (
                'Алексей Романов',
                'Профессиональный фотограф с 8-летним опытом. Специализируюсь на портретной и свадебной съемке.',
                8,
                PhotoSessionType.PORTRAIT,
                'https://alexey-romanov-photo.com',
                '@alexey_photo_pro'
            ),
            (
                'Мария Светлана',
                'Фотограф-художник, работаю в области модной и креативной фотографии.',
                5,
                PhotoSessionType.WEDDING,
                'https://maria-svetlana.ru',
                '@maria_svetlana_photo'
            ),
            (
                'Игорь Быстров',
                'Специалист по событийной фотографии и репортажной съемке.',
                12,
                PhotoSessionType.EVENT,
                '',
                '@igor_photo'
            ),
        ]

        for name, bio, experience, specialization, website, instagram in portfolios_data:
            Portfolio.objects.get_or_create(
                photographer_name=name,
                defaults={
                    'bio': bio,
                    'years_experience': experience,
                    'specialization': specialization,
                    'website': website,
                    'instagram': instagram
                }
            )

    def create_photos(self):
        """Создает фотографии"""
        self.stdout.write('Создание фотографий...')
        
        categories = Category.objects.all()
        
        photos_data = [
            ('Портрет в студии', '/media/photos/portrait_1.jpg', 2048000, 1920, 1280),
            ('Семейное фото', '/media/photos/family_1.jpg', 3145728, 2560, 1440),
            ('Свадебная церемония', '/media/photos/wedding_1.jpg', 4194304, 3840, 2160),
            ('Деловой портрет', '/media/photos/business_1.jpg', 1572864, 1600, 1200),
            ('Пейзаж на закате', '/media/photos/landscape_1.jpg', 5242880, 4032, 3024),
            ('Детская фотосессия', '/media/photos/kids_1.jpg', 2621440, 2048, 1536),
            ('Модная съемка', '/media/photos/fashion_1.jpg', 3670016, 2880, 2160),
            ('Корпоративное мероприятие', '/media/photos/corporate_1.jpg', 2097152, 1920, 1080),
        ]

        for i, (title, file_path, file_size, width, height) in enumerate(photos_data):
            category = categories[i % len(categories)]
            Photo.objects.get_or_create(
                title=title,
                defaults={
                    'file_path': file_path,
                    'file_size': file_size,
                    'width': width,
                    'height': height,
                    'category': category
                }
            )

    def create_photo_sessions(self):
        """Создает фотосессии"""
        self.stdout.write('Создание фотосессий...')
        
        clients = list(Client.objects.all())
        portfolios = list(Portfolio.objects.all())
        
        sessions_data = [
            (
                'Портретная съемка в студии',
                'Профессиональная портретная съемка в современной студии с профессиональным освещением.',
                PhotoSessionType.PORTRAIT,
                PhotoSessionStatus.COMPLETED,
                15000.00,
                2,
                'Фотостудия "Свет", ул. Арбат, 15',
                'Алексей Романов'
            ),
            (
                'Семейная фотосессия в парке',
                'Семейная фотосессия на открытом воздухе в живописном парке.',
                PhotoSessionType.PORTRAIT,
                PhotoSessionStatus.COMPLETED,
                12000.00,
                3,
                'Парк Сокольники, главная аллея',
                'Мария Светлана'
            ),
            (
                'Свадебная съемка',
                'Полный день свадебной съемки с церемонией и банкетом.',
                PhotoSessionType.WEDDING,
                PhotoSessionStatus.PROCESSING,
                45000.00,
                8,
                'ЗАГС и ресторан "Золотой век"',
                'Игорь Быстров'
            ),
            (
                'Деловая фотосессия',
                'Создание профессионального делового портрета для корпоративного сайта.',
                PhotoSessionType.PORTRAIT,
                PhotoSessionStatus.COMPLETED,
                8000.00,
                1,
                'Офис клиента, Москва-Сити',
                'Алексей Романов'
            ),
            (
                'Фотосессия с питомцем',
                'Съемка домашнего любимца в естественной обстановке.',
                PhotoSessionType.PET,
                PhotoSessionStatus.PLANNED,
                10000.00,
                2,
                'Парк "Красная Пресня"',
                'Мария Светлана'
            ),
            (
                'Предметная съемка товаров',
                'Профессиональная съемка товаров для интернет-магазина.',
                PhotoSessionType.PRODUCT,
                PhotoSessionStatus.IN_PROGRESS,
                20000.00,
                4,
                'Коммерческая студия',
                'Игорь Быстров'
            ),
        ]

        for i, (title, description, session_type, status, price, duration, location, photographer) in enumerate(sessions_data):
            client = clients[i % len(clients)]
            portfolio = portfolios[i % len(portfolios)] if i < 3 else None
            
            session = PhotoSession.objects.create(
                title=title,
                description=description,
                session_type=session_type,
                status=status,
                price=Decimal(str(price)),
                duration_hours=duration,
                location=location,
                photographer_name=photographer,
                client=client,
                portfolio=portfolio,
                is_featured=(i < 2)  # Первые 2 сессии делаем рекомендуемыми
            )

    def create_relationships(self):
        """Создает связи между фотосессиями и тегами, фотографиями"""
        self.stdout.write('Создание связей между объектами...')
        
        sessions = PhotoSession.objects.all()
        tags = list(Tag.objects.all())
        photos = list(Photo.objects.all())
        
        # Добавляем теги к фотосессиям
        for i, session in enumerate(sessions):
            # Каждой сессии добавляем 2-4 случайных тега
            session_tags = tags[i*2:(i*2)+3]
            session.tags.set(session_tags)
            
            # Добавляем фотографии к сессии через промежуточную модель
            if i < len(photos):
                # Добавляем 1-2 фото к каждой сессии
                for j in range(min(2, len(photos) - i)):
                    photo = photos[i + j]
                    PhotoSessionPhoto.objects.get_or_create(
                        photo_session=session,
                        photo=photo,
                        defaults={
                            'is_cover': (j == 0),  # Первое фото - обложка
                            'order': j + 1
                        }
                    )
