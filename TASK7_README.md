# TASK7 - Реализация Django приложения с фотосессиями

## Описание проекта

Данный проект представляет собой веб-приложение для фотографа, построенное на Django фреймворке. В рамках задания была реализована полнофункциональная система управления фотосессиями с использованием современных технологий и лучших практик разработки.

## Выполненные задачи

### 0. Модификация HTML шаблонов для использования Tailwind CSS

#### Что было сделано:
- Интегрирован Tailwind CSS через CDN
- Обновлены все HTML шаблоны с использованием utility-first подхода
- Реализован современный responsive дизайн

#### Фрагменты кода:

**base.html - подключение Tailwind CSS:**
```html path=MainApp/templates/base.html start=8
<script src="https://cdn.tailwindcss.com"></script>
```

**Обновленная навигация с Tailwind классами:**
```html path=MainApp/templates/base.html start=20
<ul class="flex space-x-8">
    <li><a href="{% url 'index' %}" class="text-gray-700 hover:text-blue-600 transition-colors">Главная</a></li>
    <li><a href="{% url 'photo_sessions_list' %}" class="text-gray-700 hover:text-blue-600 transition-colors">Фотосессии</a></li>
    <li><a href="{% url 'order' 1 %}" class="text-gray-700 hover:text-blue-600 transition-colors">Мой заказ</a></li>
    <li><a href="#" class="text-gray-700 hover:text-blue-600 transition-colors">О нас</a></li>
    <li><a href="#" class="text-gray-700 hover:text-blue-600 transition-colors">Контакты</a></li>
</ul>
```

### 1. Создание модели БД с перечислениями и пользовательским менеджером

#### Что было сделано:
- Создана модель `PhotoSession` с полным набором полей
- Реализованы два класса перечислений: `PhotoSessionType` и `PhotoSessionStatus`
- Создан пользовательский менеджер `PhotoSessionManager` с дополнительными методами
- Добавлено автоматическое создание слагов с транслитерацией русского текста

#### Фрагменты кода:

**Перечисления (Enum классы):**
```python path=MainApp/models.py start=7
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
```

**Пользовательский менеджер модели:**
```python path=MainApp/models.py start=26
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
```

**Основная модель PhotoSession:**
```python path=MainApp/models.py start=52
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
    
    # ... другие поля
    
    # Пользовательский менеджер
    objects = PhotoSessionManager()
```

### 2. Создание и применение миграций

#### Команды выполнения:
```bash
python manage.py makemigrations
python manage.py migrate
```

#### Результат:
- Успешно создана миграция `MainApp/migrations/0001_initial.py`
- Применены все миграции, включая системные Django миграции
- Создана таблица для модели PhotoSession в SQLite базе данных

### 3. Заполнение БД тестовыми данными через management команду

#### Создана команда populate_data.py:
```python path=MainApp/management/commands/populate_data.py start=7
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
                'description': 'Красивая фотосессия для влюбленных в живописном парке...',
                'session_type': PhotoSessionType.PORTRAIT,
                'status': PhotoSessionStatus.COMPLETED,
                'price': Decimal('5000.00'),
                # ... остальные поля
            },
            # ... другие записи
        ]
```

#### Результат выполнения:
```
python manage.py populate_data
Начинаю заполнение базы данных...
Очистили старые данные.
Создана фотосессия: Романтическая фотосессия в парке (slug: romanticheskaya-fotosessiya-v-parke)
Создана фотосессия: Съемка домашнего питомца (slug: semka-domashnego-pitomtsa)
...
Успешно создано 6 фотосессий!
```

### 4. Проверка данных в БД

#### Создана команда check_database.py для проверки:
```python path=MainApp/management/commands/check_database.py start=8
def handle(self, *args, **options):
    self.stdout.write(
        self.style.SUCCESS('=== Проверка базы данных ===')
    )
    
    # Общая статистика
    total_count = PhotoSession.objects.count()
    self.stdout.write(f'\nВсего фотосессий в БД: {total_count}')
    
    # Статистика по типам
    self.stdout.write('\n--- Статистика по типам ---')
    for session_type in PhotoSessionType:
        count = PhotoSession.objects.by_type(session_type).count()
        self.stdout.write(f'{session_type.label}: {count} сессий')
```

#### Результат проверки:
```
=== Проверка базы данных ===
Всего фотосессий в БД: 6

--- Статистика по типам ---
Съемка питомца: 1 сессий
Ландшафтная съемка: 1 сессий
Предметная съемка: 1 сессий
Портретная съемка: 2 сессий
Свадебная съемка: 1 сессий

--- Ценовая статистика ---
Минимальная цена: 3500 руб.
Максимальная цена: 25000 руб.
Средняя цена: 8416.67 руб.
```

### 5. Реализация CRUD операций через management команды

#### Созданы интерактивные команды:

**1. create_session.py - Создание записи:**
```python path=MainApp/management/commands/create_session.py start=9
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
        # ... остальная логика интерактивного ввода
```

**2. read_session.py - Чтение записи:**
```python path=MainApp/management/commands/read_session.py start=9
def handle(self, *args, **options):
    # Показываем список всех фотосессий
    sessions = PhotoSession.objects.all()[:10]
    
    # Способ поиска
    search_method = input('\nКак искать? (1 - по ID, 2 - по slug): ').strip()
    
    if search_method == '1':
        session_id = int(input('Введите ID фотосессии: '))
        photo_session = PhotoSession.objects.get(id=session_id)
```

**3. update_session.py - Обновление записи:**
```python path=MainApp/management/commands/update_session.py start=28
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
```

**4. delete_session.py - Удаление записи:**
```python path=MainApp/management/commands/delete_session.py start=37
# Подтверждение удаления
confirmation = input('\nВы уверены, что хотите удалить эту фотосессию? (yes/no): ').lower()

if confirmation in ['yes', 'y', 'да', 'д']:
    session_title = photo_session.title
    session_id = photo_session.id
    photo_session.delete()
```

**5. filter_sessions.py - Фильтрация записей:**
```python path=MainApp/management/commands/filter_sessions_new.py start=23
# Выбираем критерий фильтрации
self.stdout.write('\nДоступные критерии фильтрации:')
self.stdout.write('1. По типу фотосессии')
self.stdout.write('2. По статусу')
self.stdout.write('3. По диапазону цен')
self.stdout.write('4. По фотографу')
self.stdout.write('5. Только рекомендуемые')
self.stdout.write('6. Только активные (не отмененные)')
```

**6. sort_sessions.py - Сортировка записей:**
```python path=MainApp/management/commands/sort_sessions.py start=21
# Выбираем критерий сортировки
self.stdout.write('\nДоступные критерии сортировки:')
self.stdout.write('1. По дате создания (новые первыми)')
self.stdout.write('2. По дате создания (старые первыми)')
self.stdout.write('3. По цене (по возрастанию)')
self.stdout.write('4. По цене (по убыванию)')
# ... остальные варианты
```

### 6. Обеспечение отображения данных на веб-страницах

#### Обновлены Views:
```python path=MainApp/views.py start=8
def index(request):
    # Получаем рекомендуемые фотосессии из БД
    featured_sessions = PhotoSession.objects.filter(is_featured=True)[:6]
    return render(request, 'index.html', {
        'title': 'Фотоуслуги',
        'current_year': datetime.now().year,
        'featured_sessions': featured_sessions,
    })
```

#### Новые Views для работы с фотосессиями:
```python path=MainApp/views.py start=49
def photo_sessions_list(request):
    """Список всех фотосессий"""
    sessions = PhotoSession.objects.active().order_by('-created_at')
    
    # Фильтрация по типу
    session_type = request.GET.get('type')
    if session_type and session_type in [choice[0] for choice in PhotoSessionType.choices]:
        sessions = sessions.filter(session_type=session_type)
    
    # Фильтрация по статусу
    status = request.GET.get('status')
    if status and status in [choice[0] for choice in PhotoSessionStatus.choices]:
        sessions = sessions.filter(status=status)
```

### 7. Реализация отображения по слагам

#### URL Patterns:
```python path=MainApp/urls.py start=12
# Новые URL для фотосессий
path('sessions/', views.photo_sessions_list, name='photo_sessions_list'),
path('sessions/<slug:slug>/', views.photo_session_detail, name='photo_session_detail'),
path('sessions/type/<str:session_type>/', views.photo_sessions_by_type, name='photo_sessions_by_type'),
```

#### View для отображения по слагу:
```python path=MainApp/views.py start=73
def photo_session_detail(request, slug):
    """Детальная информация о фотосессии по слагу"""
    session = get_object_or_404(PhotoSession, slug=slug)
    
    # Похожие фотосессии того же типа
    related_sessions = PhotoSession.objects.filter(
        session_type=session.session_type
    ).exclude(id=session.id).filter(is_featured=True)[:3]
    
    context = {
        'session': session,
        'related_sessions': related_sessions,
    }
    
    return render(request, 'photo_session_detail.html', context)
```

### 8. Автоматическая генерация слагов

#### Реализация в модели:
```python path=MainApp/models.py start=130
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
```

## Структура проекта

```
PhotographerSite/
├── MainApp/
│   ├── management/
│   │   └── commands/
│   │       ├── populate_data.py      # Заполнение тестовыми данными
│   │       ├── create_session.py     # Создание фотосессии
│   │       ├── read_session.py       # Чтение фотосессии
│   │       ├── update_session.py     # Обновление фотосессии
│   │       ├── delete_session.py     # Удаление фотосессии
│   │       ├── filter_sessions.py    # Фильтрация фотосессий
│   │       ├── sort_sessions.py      # Сортировка фотосессий
│   │       └── check_database.py     # Проверка данных в БД
│   ├── templates/
│   │   ├── base.html                 # Базовый шаблон с Tailwind CSS
│   │   ├── index.html                # Главная страница
│   │   ├── photo_sessions_list.html  # Список всех фотосессий
│   │   ├── photo_session_detail.html # Детальная страница фотосессии
│   │   ├── order.html                # Страница заказа
│   │   └── 404.html                  # Страница ошибки 404
│   ├── models.py                     # Модели с Enum и custom manager
│   ├── views.py                      # Views для отображения данных
│   └── urls.py                       # URL patterns
├── db.sqlite3                        # База данных SQLite
└── manage.py                         # Django management utility
```

## Использование системы

### Запуск команд для работы с данными:

1. **Заполнение БД тестовыми данными:**
   ```bash
   python manage.py populate_data
   ```

2. **Создание новой фотосессии:**
   ```bash
   python manage.py create_session
   ```

3. **Просмотр фотосессии:**
   ```bash
   python manage.py read_session
   ```

4. **Обновление фотосессии:**
   ```bash
   python manage.py update_session
   ```

5. **Удаление фотосессии:**
   ```bash
   python manage.py delete_session
   ```

6. **Фильтрация фотосессий:**
   ```bash
   python manage.py filter_sessions
   ```

7. **Сортировка фотосессий:**
   ```bash
   python manage.py sort_sessions
   ```

8. **Проверка данных:**
   ```bash
   python manage.py check_database
   ```

### Веб-интерфейс:

1. **Главная страница** (`/`) - отображает рекомендуемые фотосессии из БД
2. **Список всех фотосессий** (`/sessions/`) - с фильтрацией по типу и статусу
3. **Детальная страница фотосессии** (`/sessions/<slug>/`) - подробная информация по слагу
4. **Фотосессии по типу** (`/sessions/type/<type>/`) - фильтрация по типу

## Ключевые особенности реализации

### 1. Использование Enum классов
- `PhotoSessionType` и `PhotoSessionStatus` наследуются от `models.TextChoices`
- Обеспечивают типобезопасность и удобство использования
- Автоматическое отображение человекочитаемых названий

### 2. Пользовательский менеджер модели
- Методы для фильтрации: `active()`, `by_type()`, `completed()`, `in_progress()`
- Метод для фильтрации по ценовому диапазону: `by_price_range()`
- Упрощает работу с запросами к БД

### 3. Автоматическая генерация слагов
- Транслитерация русских названий в латиницу
- Обеспечение уникальности слагов
- Автоматическое создание при сохранении модели

### 4. Интерактивные management команды
- Все команды работают в интерактивном режиме с prompts
- Валидация пользовательского ввода
- Обработка ошибок и исключений
- Красивый вывод с использованием Django стилей

### 5. Современный дизайн с Tailwind CSS
- Responsive дизайн для всех устройств
- Современные UI компоненты
- Градиенты, тени, анимации переходов
- Consistent цветовая схема

## Тестирование функциональности

Все реализованные функции протестированы:
- ✅ Создание записей через команду
- ✅ Чтение записей по ID и slug
- ✅ Обновление полей записей
- ✅ Удаление записей с подтверждением
- ✅ Фильтрация по различным критериям
- ✅ Сортировка по различным полям
- ✅ Отображение данных на веб-страницах
- ✅ Навигация по слагам
- ✅ Работа пользовательского менеджера
- ✅ Использование Enum классов

## Запуск проекта

1. Убедитесь, что Django установлен
2. Перейдите в директорию проекта: `cd PhotographerSite`
3. Примените миграции: `python manage.py migrate`
4. Заполните БД тестовыми данными: `python manage.py populate_data`
5. Запустите сервер: `python manage.py runserver`
6. Откройте браузер по адресу: `http://127.0.0.1:8000/`

Проект готов к использованию и демонстрирует все требуемые функции!
