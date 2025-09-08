from django.urls import path
from . import views, converters
from django.urls import register_converter

register_converter(converters.DateOrder, "date_order")

urlpatterns = [
    path('', views.index, name='index'),
    path('order/<int:order_id>/', views.order, name='order'),
    path('delivery/<int:year>/<int:month>/<int:day>/', views.date_delivery, name='delivery_date'),
    
    # URL для фотосессий
    path('sessions/', views.photo_sessions_list, name='photo_sessions_list'),
    path('sessions/<slug:slug>/', views.photo_session_detail, name='photo_session_detail'),
    path('sessions/type/<str:session_type>/', views.photo_sessions_by_type, name='photo_sessions_by_type'),
    
    # URL для тегов
    path('tags/', views.tag_list, name='tag_list'),
    path('tags/<str:tag_name>/', views.sessions_by_tag, name='sessions_by_tag'),
    
    # URL для клиентов
    path('client/<int:client_id>/', views.client_dashboard, name='client_dashboard'),
    
    # URL для портфолио
    path('portfolio/<int:portfolio_id>/', views.portfolio_detail, name='portfolio_detail'),
    
    # URL для статистики
    path('statistics/', views.statistics_view, name='statistics'),
]


handler404 = 'MainApp.views.page_not_found'