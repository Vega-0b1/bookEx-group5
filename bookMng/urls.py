from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('postbook', views.postbook, name='postbook'),
    path('displaybooks', views.displaybooks, name='displaybooks'),
    path('book_detail/<int:book_id>', views.book_detail, name='book_detail'),
    path('mybooks', views.mybooks, name='mybooks'),
    path('book_delete/<int:book_id>', views.book_delete, name='book_delete'),
    path('toggle_favorite/<int:book_id>', views.toggle_favorite, name = 'toggle_favorite'),
    path('rate/<int:book_id>', views.rate, name='rate'),
    path('searchbooks', views.findbooks, name='findbooks'),
    path('aboutus', views.aboutus, name='aboutus'),
path('cart', views.view_cart, name='view_cart'),
    path('add_to_cart/<int:book_id>', views.add_to_cart, name='add_to_cart'),
    path('remove_from_cart/<int:book_id>', views.remove_from_cart, name='remove_from_cart'),
    path('clear_cart', views.clear_cart, name='clear_cart'),
]

