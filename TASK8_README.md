# ЗАДАНИЕ 8: Расширение БД и демонстрация ORM-функций Django

## Обзор выполненной работы

В рамках данного задания была выполнена работа по расширению базы данных сайта фотографа с добавлением новых таблиц и связей, реализацией системы тегов, и демонстрацией различных возможностей Django ORM.

---

## 1. ДОБАВЛЕНИЕ ТАБЛИЦ В БД И УСТАНОВКА СВЯЗЕЙ

### 1.1 Новые модели данных

В файле `MainApp/models.py` были добавлены следующие модели:

#### Tag (Теги) - демонстрация ManyToManyField

```python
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
```

**Принцип работы**: Модель Tag представляет теги, которые могут быть присвоены фотосессиям. Использует связь many-to-many с моделью PhotoSession через промежуточную таблицу.

#### Client (Клиенты) - демонстрация ForeignKey

```python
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
    
    @property
    def age(self):
        """Вычисляемое поле для возраста клиента"""
        if self.birth_date:
            from datetime import date
            today = date.today()
            return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        return None
```

**Принцип работы**: Модель Client хранит информацию о клиентах. Связана с PhotoSession через ForeignKey (один клиент может иметь много фотосессий). Включает вычисляемое поле `age` для демонстрации работы с @property.

#### Portfolio (Портфолио) - демонстрация OneToOneField

```python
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
```

**Принцип работы**: Модель Portfolio представляет портфолио фотографов. Связана с PhotoSession через OneToOneField (одно портфолио может иметь одну основную фотосессию).

#### Category и Photo - дополнительные модели

```python
class Category(models.Model):
    """Модель категории фотографий"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)

class Photo(models.Model):
    """Модель фотографии"""
    title = models.CharField(max_length=200)
    file_path = models.CharField(max_length=500)
    file_size = models.PositiveIntegerField()
    width = models.PositiveIntegerField()
    height = models.PositiveIntegerField()
    
    # ForeignKey связь с Category
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='photos'
    )
```

### 1.2 Связи между моделями в PhotoSession

В основную модель PhotoSession были добавлены все типы связей:

```python
class PhotoSession(models.Model):
    # ... существующие поля ...
    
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
    
    # Связь с фотографиями через промежуточную модель
    photos = models.ManyToManyField(
        'Photo',
        through='PhotoSessionPhoto',
        related_name='sessions',
        blank=True,
        verbose_name='Фотографии'
    )
```

### 1.3 Промежуточная модель для Many-to-Many

```python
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
```

**Принцип работы**: Промежуточная модель позволяет хранить дополнительную информацию о связи между фотосессией и фотографиями, такую как порядок фотографий и отметка об обложке.

---

## 2. СИСТЕМА ТЕГОВ

### 2.1 Template Tags для работы с тегами

В файле `MainApp/templatetags/photo_tags.py` были реализованы следующие теги:

#### Популярные теги

```python
@register.simple_tag
def get_popular_tags(limit=10):
    """Получает популярные теги с количеством связанных фотосессий"""
    return Tag.objects.annotate(
        session_count=Count('photo_sessions')
    ).filter(session_count__gt=0).order_by('-session_count')[:limit]
```

**Принцип работы**: Использует аннотацию с Count для подсчета связанных фотосессий и сортировку по популярности.

#### Облако тегов

```python
@register.inclusion_tag('tags/tag_cloud.html')
def tag_cloud(max_tags=20):
    """Отображает облако тегов"""
    tags = Tag.objects.annotate(
        session_count=Count('photo_sessions')
    ).filter(session_count__gt=0).order_by('-session_count')[:max_tags]
    
    # Вычисляем размеры для облака тегов
    if tags:
        max_count = max(tag.session_count for tag in tags)
        min_count = min(tag.session_count for tag in tags)
        
        for tag in tags:
            # Размер от 1 до 5 в зависимости от популярности
            if max_count == min_count:
                tag.size = 3
            else:
                tag.size = 1 + 4 * (tag.session_count - min_count) / (max_count - min_count)
    
    return {'tags': tags}
```

**Принцип работы**: Создает визуальное облако тегов с размером, зависящим от популярности. Использует inclusion_tag для рендеринга в отдельном шаблоне.

#### Фильтрация по тегам с использованием Q-объектов

```python
@register.simple_tag
def filter_sessions_by_tags(tag_names_list):
    """Фильтрует фотосессии по списку тегов"""
    if not tag_names_list:
        return PhotoSession.objects.all()
    
    # Используем Q объекты для сложной фильтрации
    q_objects = Q()
    for tag_name in tag_names_list:
        q_objects |= Q(tags__name=tag_name)
    
    return PhotoSession.objects.filter(q_objects).distinct()
```

### 2.2 Вывод информации с использованием тегов в представлениях

```python
def index(request):
    # Получаем рекомендуемые фотосессии с тегами
    featured_sessions = PhotoSession.objects.filter(
        is_featured=True
    ).prefetch_related('tags')[:6]
    
    # Получаем популярные теги
    popular_tags = Tag.objects.annotate(
        session_count=Count('photo_sessions')
    ).filter(session_count__gt=0).order_by('-session_count')[:10]
    
    # Статистика по сайту
    stats = PhotoSession.objects.aggregate(
        total_sessions=Count('id'),
        avg_price=Avg('price'),
        total_revenue=Sum('price')
    )
    
    return render(request, 'index.html', {
        'featured_sessions': featured_sessions,
        'popular_tags': popular_tags,
        'stats': stats,
    })
```

**Принцип работы**: Использует `prefetch_related` для оптимизации загрузки связанных тегов и агрегатные функции для вычисления статистики.

---

## 3. ДЕМОНСТРАЦИЯ ORM-ФУНКЦИЙ

### 3.1 Методы выборки записей

#### Базовые методы (first, last, count, exists)

```python
# Количество записей
total_sessions = PhotoSession.objects.count()

# Первая и последняя записи
first_session = PhotoSession.objects.first()
last_session = PhotoSession.objects.last()

# Проверка существования
has_portrait_sessions = PhotoSession.objects.filter(
    session_type=PhotoSessionType.PORTRAIT
).exists()

# Уникальные значения
unique_types = PhotoSession.objects.values_list(
    'session_type', flat=True
).distinct()

# Сортировка
expensive_sessions = PhotoSession.objects.order_by('-price')[:3]
```

**Принцип работы**: Эти методы позволяют получать базовую информацию о QuerySet без загрузки всех объектов в память.

### 3.2 Класс Q для сложных запросов

#### Логические операции

```python
# Логическое И (AND)
portrait_completed = PhotoSession.objects.filter(
    Q(session_type=PhotoSessionType.PORTRAIT) & 
    Q(status=PhotoSessionStatus.COMPLETED)
)

# Логическое ИЛИ (OR)
portrait_or_wedding = PhotoSession.objects.filter(
    Q(session_type=PhotoSessionType.PORTRAIT) |
    Q(session_type=PhotoSessionType.WEDDING)
)

# Логическое НЕ (NOT)
not_cancelled = PhotoSession.objects.filter(
    ~Q(status=PhotoSessionStatus.CANCELLED)
)

# Сложные комбинации
complex_query = PhotoSession.objects.filter(
    (Q(session_type=PhotoSessionType.PORTRAIT) & Q(price__gt=15000)) |
    Q(session_type=PhotoSessionType.WEDDING)
)
```

**Принцип работы**: Класс Q позволяет создавать сложные условия поиска с использованием логических операторов AND (&), OR (|) и NOT (~).

### 3.3 Класс F для работы с полями

#### Сравнение и математические операции

```python
# Сравнение полей между собой
expensive_per_hour = PhotoSession.objects.filter(
    price__gt=F('duration_hours') * 1000
)

# Вычисления с полями
sessions_with_hourly_rate = PhotoSession.objects.annotate(
    hourly_rate=F('price') / F('duration_hours')
).order_by('-hourly_rate')

# Обновление с использованием F
updated_count = PhotoSession.objects.filter(
    session_type=PhotoSessionType.PORTRAIT
).update(
    price=F('price') * Decimal('1.1')
)
```

**Принцип работы**: Класс F позволяет ссылаться на значения полей базы данных и выполнять вычисления на стороне СУБД, что более эффективно, чем загрузка данных в Python.

### 3.4 Values и аннотации

#### Получение конкретных полей

```python
# Получение только нужных полей
session_info = PhotoSession.objects.values(
    'title', 'price', 'session_type'
)

# Список кортежей
session_prices = PhotoSession.objects.values_list('title', 'price')

# Плоский список
only_titles = PhotoSession.objects.values_list('title', flat=True)
```

#### Аннотации с вычисляемыми полями

```python
sessions_annotated = PhotoSession.objects.annotate(
    title_length=Length('title'),
    price_per_hour=F('price') / F('duration_hours'),
    is_expensive=Case(
        When(price__gt=20000, then=Value(True)),
        default=Value(False),
        output_field=IntegerField()
    )
)
```

**Принцип работы**: Аннотации добавляют вычисляемые поля к QuerySet, используя функции базы данных. Case/When позволяет создавать условные выражения.

### 3.5 Агрегирующие функции (Count, Sum, Max, Min, Avg)

#### Базовые агрегации

```python
price_stats = PhotoSession.objects.aggregate(
    total_sessions=Count('id'),
    avg_price=Avg('price'),
    max_price=Max('price'),
    min_price=Min('price'),
    total_revenue=Sum('price')
)
```

#### Группировка записей

```python
# Статистика по типам фотосессий
type_stats = PhotoSession.objects.values('session_type').annotate(
    count=Count('id'),
    avg_price=Avg('price'),
    total_revenue=Sum('price')
).order_by('-total_revenue')

# Агрегация со связанными моделями
client_stats = Client.objects.annotate(
    session_count=Count('photo_sessions'),
    total_spent=Sum('photo_sessions__price')
).filter(session_count__gt=0).order_by('-total_spent')
```

**Принцип работы**: Агрегатные функции выполняют вычисления на стороне базы данных. Values() группирует записи, а annotate() добавляет агрегированные значения к каждой группе.

### 3.6 Вычисления на стороне СУБД

#### Функции работы со строками

```python
sessions_with_length = PhotoSession.objects.annotate(
    title_length=Length('title'),
    title_upper=Upper('title'),
    title_lower=Lower('title')
)
```

#### Функции работы с датами

```python
# Извлечение частей даты
sessions_with_date_parts = PhotoSession.objects.annotate(
    created_year=Extract('created_at', 'year'),
    created_month=Extract('created_at', 'month'),
    created_day=Extract('created_at', 'day')
)

# Усечение дат для группировки
daily_stats = PhotoSession.objects.annotate(
    date=Trunc('created_at', 'day')
).values('date').annotate(
    count=Count('id')
).order_by('date')
```

**Принцип работы**: Функции базы данных (Length, Upper, Lower, Extract, Trunc) выполняют преобразования данных на стороне СУБД, что более эффективно для больших объемов данных.

### 3.7 Сложные запросы

#### Условная агрегация

```python
status_breakdown = PhotoSession.objects.aggregate(
    total=Count('id'),
    completed=Count('id', filter=Q(status=PhotoSessionStatus.COMPLETED)),
    in_progress=Count('id', filter=Q(status=PhotoSessionStatus.IN_PROGRESS)),
    planned=Count('id', filter=Q(status=PhotoSessionStatus.PLANNED))
)
```

#### Работа с Many-to-Many связями

```python
# Популярные теги
popular_tags = Tag.objects.annotate(
    usage_count=Count('photo_sessions')
).filter(usage_count__gt=0).order_by('-usage_count')

# Фотосессии с несколькими тегами
sessions_with_multiple_tags = PhotoSession.objects.annotate(
    tag_count=Count('tags')
).filter(tag_count__gt=1).order_by('-tag_count')
```

**Принцип работы**: Условная агрегация использует параметр filter в агрегатных функциях. При работе с M2M связями Django автоматически создает JOIN'ы для подсчета связанных объектов.

---

## 4. СОЗДАНИЕ ДЕМОНСТРАЦИОННЫХ ДАННЫХ

### 4.1 Management Command

Была создана команда Django `create_demo_data` в файле `MainApp/management/commands/create_demo_data.py`:

```python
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
```

**Принцип работы**: Management command позволяет выполнять административные задачи через Django CLI. Использует транзакции для обеспечения целостности данных.

### 4.2 Заполнение данными

Команда создает:
- 12 тегов с описаниями
- 6 категорий фотографий
- 6 клиентов с различными характеристиками
- 3 портфолио фотографов
- 8 фотографий в разных категориях
- 6 фотосессий с разными статусами и связями
- Связи между всеми объектами

---

## 5. РЕЗУЛЬТАТЫ ДЕМОНСТРАЦИИ

### 5.1 Запуск демонстрационного скрипта

Создан скрипт `orm_demo.py`, который демонстрирует все описанные возможности ORM:

```bash
cd /home/anton/Documents/PhotographerSiteFinal
source venv/bin/activate
python orm_demo.py
```

### 5.2 Пример вывода демонстрации

```
============================================================
 1. МЕТОДЫ ВЫБОРКИ ЗАПИСЕЙ (first, last, count и др.)
============================================================
Общее количество фотосессий: 6
Первая фотосессия: Предметная съемка товаров (Предметная съемка)
Количество завершенных фотосессий: 3
Топ-3 дорогие фотосессии:
  Свадебная съемка: 45000.00 ₽
  Предметная съемка товаров: 20000.00 ₽
  Портретная съемка в студии: 15000.00 ₽

============================================================
 5. АГРЕГИРУЮЩИЕ ФУНКЦИИ
============================================================
Статистика по ценам фотосессий:
  Всего фотосессий: 6
  Средняя цена: 18333.33 ₽
  Максимальная цена: 45000 ₽
  Минимальная цена: 8000.00 ₽
  Общая выручка: 110000 ₽
```

---

## 6. ЗАКЛЮЧЕНИЕ

### 6.1 Выполненные требования

✅ **Добавлены таблицы в БД с установкой всех видов связей:**
- ForeignKey (Client → PhotoSession)
- OneToOneField (Portfolio → PhotoSession)
- ManyToManyField (Tag ↔ PhotoSession)
- ManyToManyField через промежуточную модель (Photo ↔ PhotoSession)

✅ **Добавлена система тегов с выводом информации:**
- Template tags для работы с тегами
- Облако тегов с визуализацией
- Фильтрация по тегам
- Статистика по тегам

✅ **Использованы все требуемые ORM-функции:**
- Методы выборки: first(), last(), count(), exists(), distinct(), order_by()
- Классы Q для сложных запросов
- Классы F для работы с полями и математических операций
- Values() для получения конкретных полей
- Агрегатные функции: Count, Sum, Max, Min, Avg
- Вычисления на стороне СУБД: Length, Upper, Lower, Extract, Trunc
- Группировка записей и аннотации

✅ **Демонстрация через консоль:**
- Создан полнофункциональный скрипт `orm_demo.py`
- Все операции выполняются и выводят результаты
- Показаны принципы работы каждой функции

### 6.2 Технические особенности

- Использованы индексы базы данных для оптимизации запросов
- Применены `prefetch_related` и `select_related` для оптимизации N+1 проблемы
- Реализованы пользовательские менеджеры модели
- Добавлены вычисляемые поля (@property)
- Использованы транзакции для обеспечения целостности данных

### 6.3 Структура проекта

```
PhotographerSiteFinal/
├── MainApp/
│   ├── models.py                    # Расширенные модели с новыми связями
│   ├── views.py                     # Представления с поддержкой тегов
│   ├── templatetags/
│   │   └── photo_tags.py           # Пользовательские template tags
│   └── management/
│       └── commands/
│           └── create_demo_data.py # Команда для создания данных
├── templates/
│   └── tags/
│       └── tag_cloud.html          # Шаблон облака тегов
├── orm_demo.py                     # Демонстрационный скрипт
└── TASK8_README.md                 # Этот файл
```

Все требования задания выполнены в полном объеме с подробной демонстрацией принципов работы каждой функции Django ORM.
