from django.urls import path
from . import views

urlpatterns = [
    # When the user visits the root of this app, trigger the 'home' view
    path('', views.home, name='home'),
    path('search/', views.search, name='search'),
    path('search/suggestions/', views.search_suggestions, name='search_suggestions'),
    path('watchlist/add/<int:movie_id>/', views.add_to_watchlist, name='add_to_watchlist'),
    path('watchlist/remove/<int:movie_id>/', views.remove_from_watchlist, name='remove_from_watchlist'),
    path('watchlist/', views.view_watchlist, name='view_watchlist'),
    path('register/', views.register, name='register'),
    path('movie/<int:movie_id>/', views.movie_detail, name='movie_detail'),
    path('movie/<int:movie_id>/trailer/', views.watch_trailer, name='watch_trailer'),
    path('movie/<int:movie_id>/review/', views.add_review, name='add_review'),
    path('review/delete/<int:review_id>/', views.delete_review, name='delete_review'),
    path('account/', views.user_profile, name='user_profile'),
    path('account/delete/', views.delete_account, name='delete_account'),
]