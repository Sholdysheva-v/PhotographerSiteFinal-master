# URL-структура проекта "Фотоуслуги"

## Основные страницы

### Главная страница
- **URL**: `/`
- **View**: `views.index`
- **Name**: `index`
- **Шаблон**: `index.html`
- **Описание**: Главная страница с рекомендуемыми фотосессиями и статистикой

### Заказы
- **URL**: `/order/<int:order_id>/`
- **View**: `views.order`
- **Name**: `order`
- **Шаблон**: `order.html`
- **Описание**: Детали конкретного заказа

### Доставка
- **URL**: `/delivery/<int:year>/<int:month>/<int:day>/`
- **View**: `views.date_delivery`
- **Name**: `delivery_date`
- **Описание**: Назначение даты доставки с валидацией

## Фотосессии

### Список всех фотосессий
- **URL**: `/sessions/`
- **View**: `views.photo_sessions_list`
- **Name**: `photo_sessions_list`
- **Шаблон**: `photo_sessions_list.html`
- **Описание**: Список всех активных фотосессий с фильтрацией и сортировкой

### Детальная страница фотосессии
- **URL**: `/sessions/<slug:slug>/`
- **View**: `views.photo_session_detail`
- **Name**: `photo_session_detail`
- **Шаблон**: `photo_session_detail.html`
- **Описание**: Подробная информация о конкретной фотосессии

### Фотосессии по типу
- **URL**: `/sessions/type/<str:session_type>/`
- **View**: `views.photo_sessions_by_type`
- **Name**: `photo_sessions_by_type`
- **Шаблон**: `photo_sessions_by_type.html`
- **Описание**: Фотосессии определенного типа
- **Доступные типы**:
  - `portrait` - Портретная съемка
  - `wedding` - Свадебная съемка
  - `family` - Семейная съемка
  - `children` - Детская съемка
  - `event` - Событийная съемка

## Теги

### Список всех тегов
- **URL**: `/tags/`
- **View**: `views.tag_list`
- **Name**: `tag_list`
- **Шаблон**: `tag_list.html`
- **Описание**: Список всех тегов с статистикой использования

### Фотосессии по тегу
- **URL**: `/tags/<str:tag_name>/`
- **View**: `views.sessions_by_tag`
- **Name**: `sessions_by_tag`
- **Шаблон**: `sessions_by_tag.html`
- **Описание**: Фотосессии с конкретным тегом

## Клиенты

### Панель клиента
- **URL**: `/client/<int:client_id>/`
- **View**: `views.client_dashboard`
- **Name**: `client_dashboard`
- **Шаблон**: `client_dashboard.html`
- **Описание**: Персональная панель клиента с его фотосессиями и статистикой

## Портфолио

### Детали портфолио
- **URL**: `/portfolio/<int:portfolio_id>/`
- **View**: `views.portfolio_detail`
- **Name**: `portfolio_detail`
- **Шаблон**: `portfolio_detail.html`
- **Описание**: Детальная информация о портфолио с галереей работ

## Статистика

### Страница статистики
- **URL**: `/statistics/`
- **View**: `views.statistics_view`
- **Name**: `statistics`
- **Шаблон**: `statistics.html`
- **Описание**: Общая статистика по фотосессиям, клиентам и доходам

## Обработка ошибок

### Страница 404
- **Handler**: `MainApp.views.page_not_found`
- **Шаблон**: `404.html`
- **Описание**: Кастомная страница для ошибки 404

## Примеры использования в шаблонах

### Создание ссылок
```html
<!-- Ссылка на главную -->
<a href="{% url 'index' %}">Главная</a>

<!-- Ссылка на фотосессию -->
<a href="{% url 'photo_session_detail' session.slug %}">{{ session.title }}</a>

<!-- Ссылка на фотосессии по типу -->
<a href="{% url 'photo_sessions_by_type' 'wedding' %}">Свадебные фотосессии</a>

<!-- Ссылка на тег -->
<a href="{% url 'sessions_by_tag' tag.name %}">{{ tag.name }}</a>

<!-- Ссылка на панель клиента -->
<a href="{% url 'client_dashboard' client.id %}">Мой профиль</a>

<!-- Ссылка на портфолио -->
<a href="{% url 'portfolio_detail' portfolio.id %}">{{ portfolio.title }}</a>
```

### Активная навигация
```html
<!-- Проверка активного пункта меню -->
<li class="{% if request.resolver_match.url_name == 'photo_sessions_list' %}active{% endif %}">
    <a href="{% url 'photo_sessions_list' %}">Фотосессии</a>
</li>
```

## Заметки по разработке

1. Все URL-маршруты используют четкие, SEO-дружественные пути
2. Для детальных страниц используются slug'и и ID для лучшей производительности
3. Обработчик 404 возвращает кастомную страницу с полезной информацией
4. Навигация поддерживает выпадающие меню для лучшего UX
5. Все маршруты имеют понятные имена для использования в шаблонах

## Структура навигации

```
Главная (/)
├── Фотосессии (/sessions/)
│   ├── Все фотосессии
│   ├── Портретная съемка (/sessions/type/portrait/)
│   ├── Свадебная съемка (/sessions/type/wedding/)
│   ├── Семейная съемка (/sessions/type/family/)
│   ├── Детская съемка (/sessions/type/children/)
│   └── Событийная съемка (/sessions/type/event/)
├── Теги (/tags/)
├── Статистика (/statistics/)
├── Мой заказ (/order/1/)
└── Еще
    ├── О нас
    ├── Портфолио
    ├── Контакты
    └── Отзывы
```
