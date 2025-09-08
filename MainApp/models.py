from django.db import models
from django.utils.text import slugify
from django.urls import reverse
from django.contrib.auth.models import User
from django.db.models import Q, F, Count, Sum, Max, Min, Avg
from django.db.models.functions import Length, Trunc, Extract
from enum import Enum


class PhotoSessionType(models.TextChoices):
    """Перечисление типов фотосессий"""
    PET = 'pet', 'Съемка питомца'
    LANDSCAPE = 'landscape', 'Ландшафтная съемка'
    PRODUCT = 'product', 'Предметная съемка'
    PORTRAIT = 'portrait', 'Портретная съемка'
    WEDDING = 'wedding', 'Свадебная съемка'
    EVENT = 'event', 'Событийная съемка'


class PhotoSessionStatus(models.TextChoices):
    """Перечисление статусов фотосессий"""
    PLANNED = 'planned', 'Запланирована'
    IN_PROGRESS = 'in_progress', 'В процессе'
    PROCESSING = 'processing', 'Обработка фотографий'
    COMPLETED = 'completed', 'Завершена'
    CANCELLED = 'cancelled', 'Отменена'


class PhotoSessionManager(models.Manager):
    """Пользовательский менеджер для модели PhotoSession"""
    
    def active(self):
        """Возвращает активные фотосессии (не отмененные)"""
        return self.exclude(status=PhotoSessionStatus.CANCELLED)
    
    def by_type(self, session_type):
        """Фильтрация по типу фотосессии"""
        return self.filter(session_type=session_type)
    
    def completed(self):
        """Возвращает завершенные фотосессии"""
        return self.filter(status=PhotoSessionStatus.COMPLETED)
    
    def in_progress(self):
        """Возвращает фотосессии в процессе"""
        return self.filter(status__in=[
            PhotoSessionStatus.PLANNED,
            PhotoSessionStatus.IN_PROGRESS,
            PhotoSessionStatus.PROCESSING
        ])
    
    def by_price_range(self, min_price=None, max_price=None):
        """Фильтрация по диапазону цен"""
        queryset = self.get_queryset()
        if min_price is not None:
            queryset = queryset.filter(price__gte=min_price)
        if max_price is not None:
            queryset = queryset.filter(price__lte=max_price)
        return queryset


class PhotoSession(models.Model):
    """Модель фотосессии"""
    
    title = models.CharField(
        max_length=200, 
        verbose_name='Название фотосессии',
        help_text='Краткое название фотосессии'
    )
    
    slug = models.SlugField(
        max_length=200, 
        unique=True, 
        verbose_name='Слаг',
        help_text='URL-адрес фотосессии (генерируется автоматически)'
    )
    
    description = models.TextField(
        verbose_name='Описание',
        help_text='Подробное описание фотосессии'
    )
    
    session_type = models.CharField(
        max_length=20,
        choices=PhotoSessionType.choices,
        default=PhotoSessionType.PORTRAIT,
        verbose_name='Тип фотосессии'
    )
    
    status = models.CharField(
        max_length=20,
        choices=PhotoSessionStatus.choices,
        default=PhotoSessionStatus.PLANNED,
        verbose_name='Статус'
    )
    
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name='Цена',
        help_text='Стоимость фотосессии в рублях'
    )
    
    duration_hours = models.PositiveIntegerField(
        verbose_name='Длительность (часы)',
        help_text='Продолжительность фотосессии в часах'
    )
    
    location = models.CharField(
        max_length=300,
        verbose_name='Место проведения',
        help_text='Адрес или описание места проведения фотосессии'
    )
    
    photographer_name = models.CharField(
        max_length=100,
        verbose_name='Имя фотографа'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )
    
    is_featured = models.BooleanField(
        default=False,
        verbose_name='Рекомендуемая',
        help_text='Отображать на главной странице'
    )
    
    # Связи между таблицами
    # ForeignKey - связь многие к одному
    client = models.ForeignKey(
        'Client',
        on_delete=models.CASCADE,
        related_name='photo_sessions',
        null=True, blank=True,
        verbose_name='Клиент'
    )
    
    # OneToOneField - связь один к одному
    portfolio = models.OneToOneField(
        'Portfolio',
        on_delete=models.CASCADE,
        related_name='main_session',
        null=True, blank=True,
        verbose_name='Основная съемка портфолио'
    )
    
    # ManyToManyField - связь многие ко многим
    tags = models.ManyToManyField(
        'Tag',
        related_name='photo_sessions',
        blank=True,
        verbose_name='Теги'
    )
    
    # Связь с фотографиями (через промежуточную модель)
    photos = models.ManyToManyField(
        'Photo',
        through='PhotoSessionPhoto',
        related_name='sessions',
        blank=True,
        verbose_name='Фотографии'
    )
    
    # Пользовательский менеджер
    objects = PhotoSessionManager()
    
    class Meta:
        verbose_name = 'Фотосессия'
        verbose_name_plural = 'Фотосессии'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session_type']),
            models.Index(fields=['status']),
            models.Index(fields=['slug']),
        ]
    
    def __str__(self):
        return f'{self.title} ({self.get_session_type_display()})'
    
    def save(self, *args, **kwargs):
        """Автоматическое создание слага при сохранении"""
        if not self.slug:
            from django.utils.text import slugify
            import re
            
            # Преобразуем русский текст в латиницу
            translit_dict = {
                'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e',
                'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
                'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
                'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
                'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
                ' ': '-'
            }
            
            title_lower = self.title.lower()
            translit_title = ''.join(translit_dict.get(char, char) for char in title_lower)
            self.slug = re.sub(r'[^\w\s-]', '', translit_title).strip().replace(' ', '-')
            
            # Обеспечиваем уникальность слага
            counter = 1
            original_slug = self.slug
            while PhotoSession.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f'{original_slug}-{counter}'
                counter += 1
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        """Получение URL для объекта"""
        return reverse('photo_session_detail', kwargs={'slug': self.slug})
    
    def get_status_color(self):
        """Возвращает цвет для статуса (для использования в шаблонах)"""
        status_colors = {
            PhotoSessionStatus.PLANNED: 'blue',
            PhotoSessionStatus.IN_PROGRESS: 'yellow',
            PhotoSessionStatus.PROCESSING: 'orange',
            PhotoSessionStatus.COMPLETED: 'green',
            PhotoSessionStatus.CANCELLED: 'red',
        }
        return status_colors.get(self.status, 'gray')


class Tag(models.Model):
    """Модель тегов для фотосессий (ManyToManyField)"""
    name = models.CharField(
        max_length=50, 
        unique=True,
        verbose_name='Название тега'
    )
    
    description = models.TextField(
        blank=True,
        verbose_name='Описание тега'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    
    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Client(models.Model):
    """Модель клиента (ForeignKey relation)"""
    full_name = models.CharField(
        max_length=200,
        verbose_name='Полное имя'
    )
    
    email = models.EmailField(
        unique=True,
        verbose_name='Email'
    )
    
    phone = models.CharField(
        max_length=20,
        verbose_name='Телефон'
    )
    
    birth_date = models.DateField(
        null=True, blank=True,
        verbose_name='Дата рождения'
    )
    
    registration_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата регистрации'
    )
    
    is_vip = models.BooleanField(
        default=False,
        verbose_name='VIP клиент'
    )
    
    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['-registration_date']
    
    def __str__(self):
        return f'{self.full_name} ({self.email})'
    
    @property
    def age(self):
        """Вычисляемое поле для возраста клиента"""
        if self.birth_date:
            from datetime import date
            today = date.today()
            return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        return None


class Portfolio(models.Model):
    """Модель портфолио фотографа (OneToOneField)"""
    photographer_name = models.CharField(
        max_length=100,
        verbose_name='Имя фотографа'
    )
    
    bio = models.TextField(
        verbose_name='Биография'
    )
    
    years_experience = models.PositiveIntegerField(
        verbose_name='Лет опыта'
    )
    
    specialization = models.CharField(
        max_length=20,
        choices=PhotoSessionType.choices,
        default=PhotoSessionType.PORTRAIT,
        verbose_name='Специализация'
    )
    
    website = models.URLField(
        blank=True,
        verbose_name='Веб-сайт'
    )
    
    instagram = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Instagram'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    
    class Meta:
        verbose_name = 'Портфолио'
        verbose_name_plural = 'Портфолио'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Портфолио: {self.photographer_name}'


class Category(models.Model):
    """Модель категории фотографий"""
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Название категории'
    )
    
    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name='Слаг'
    )
    
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )
    
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Photo(models.Model):
    """Модель фотографии"""
    title = models.CharField(
        max_length=200,
        verbose_name='Название фото'
    )
    
    file_path = models.CharField(
        max_length=500,
        verbose_name='Путь к файлу'
    )
    
    file_size = models.PositiveIntegerField(
        verbose_name='Размер файла (байт)'
    )
    
    width = models.PositiveIntegerField(
        verbose_name='Ширина (пиксели)'
    )
    
    height = models.PositiveIntegerField(
        verbose_name='Высота (пиксели)'
    )
    
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='photos',
        verbose_name='Категория'
    )
    
    upload_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата загрузки'
    )
    
    class Meta:
        verbose_name = 'Фотография'
        verbose_name_plural = 'Фотографии'
        ordering = ['-upload_date']
    
    def __str__(self):
        return f'{self.title} ({self.category.name})'


class PhotoSessionPhoto(models.Model):
    """Промежуточная модель для связи PhotoSession и Photo"""
    photo_session = models.ForeignKey(
        PhotoSession,
        on_delete=models.CASCADE,
        verbose_name='Фотосессия'
    )
    
    photo = models.ForeignKey(
        Photo,
        on_delete=models.CASCADE,
        verbose_name='Фотография'
    )
    
    is_cover = models.BooleanField(
        default=False,
        verbose_name='Обложка фотосессии'
    )
    
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Порядок в фотосессии'
    )
    
    added_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата добавления'
    )
    
    class Meta:
        verbose_name = 'Фото в фотосессии'
        verbose_name_plural = 'Фото в фотосессиях'
        unique_together = ('photo_session', 'photo')
        ordering = ['photo_session', 'order']
    
    def __str__(self):
        return f'{self.photo.title} в {self.photo_session.title}'
