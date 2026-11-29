import requests
from django.shortcuts import render
from django.conf import settings
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from .models import Watchlist
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import JsonResponse
from .models import Watchlist
from urllib.parse import quote_plus
from django.shortcuts import render, redirect
from django.db.models import Avg
from .models import Watchlist, Review
from django.contrib.auth import logout

def home(request):
    base_url = "https://api.themoviedb.org/3"
    api_url = f"?api_key={settings.TMDB_API_KEY}&language=en-US"

    # Fetch API categories
    trending_res = requests.get(f"{base_url}/movie/popular{api_url}&page=1").json().get('results', [])
    new_res = requests.get(f"{base_url}/movie/now_playing{api_url}&page=1").json().get('results', [])
    action_res = requests.get(f"{base_url}/discover/movie{api_url}&with_genres=28&page=1").json().get('results', [])

    context = {
        'banner_movies': trending_res[:5],        # Top 5 cycle in the hero banner
        'trending_movies': trending_res[5:15],    # Next 10 go to the trending grid
        'new_movies': new_res[:10],
        'action_movies': action_res[:10],
    }
    
    return render(request, 'movies/home.html', context)

# Forces the user to log in before they can save a movie
@login_required(login_url='login') 
def add_to_watchlist(request, movie_id):
    # Saves the link between the logged-in user and the TMDB ID
    Watchlist.objects.get_or_create(user=request.user, movie_id=movie_id)
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    if next_url:
        return redirect(next_url)
    return redirect('movie_detail', movie_id=movie_id)

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save() # Saves the new user to the database
            login(request, user) # Automatically logs them in
            return redirect('home')
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})

@login_required(login_url='login')
def view_watchlist(request):
    # 1. Ask the local database: "Get all watchlist rows for this specific user"
    saved_items = Watchlist.objects.filter(user=request.user)
    
    movies = [] # Empty list to hold the API data
    
    # 2. Loop through the database rows and fetch data from TMDB
    for item in saved_items:
        # insert the specific item.movie_id into the TMDB URL
        url = f"https://api.themoviedb.org/3/movie/{item.movie_id}?api_key={settings.TMDB_API_KEY}&language=en-US"
        
        response = requests.get(url)
        if response.status_code == 200:
            movies.append(response.json()) # Add the TMDB data to our list
            
    # 3. Send the populated list to the template
    return render(request, 'movies/watchlist.html', {'movies': movies})

def search(request):
    # 1. Grab the search term from the URL (e.g., /search/?q=inception)
    query = request.GET.get('q')
    movies = [] # Empty list in case they search for nothing
    
    # 2. If they typed something, send it to TMDB's search endpoint
    if query:
        # Notice the URL is /search/movie instead of /movie/popular
        url = f"https://api.themoviedb.org/3/search/movie?api_key={settings.TMDB_API_KEY}&language=en-US&query={query}&page=1"
        
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            movies = data.get('results', [])
            
    # 3. Send the results AND the original query back to the template
    return render(request, 'movies/search_results.html', {
        'movies': movies, 
        'query': query
    })

    from django.http import JsonResponse

def search_suggestions(request):
    query = request.GET.get('q', '')
    
    # If the search bar is empty, return an empty list
    if not query:
        return JsonResponse({'results': []})

    url = f"https://api.themoviedb.org/3/search/movie?api_key={settings.TMDB_API_KEY}&language=en-US&query={query}&page=1"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        movies = data.get('results', [])[:5] # Grab only the top 5 matches
        
        # Package exactly what the frontend needs
        results = []
        for m in movies:
            results.append({
                'id': m['id'],
                'title': m['title'],
                'year': m.get('release_date', '')[:4] if m.get('release_date') else 'N/A',
                # Fetch a tiny version of the poster (w92) for the dropdown
                'poster': f"https://image.tmdb.org/t/p/w92{m['poster_path']}" if m.get('poster_path') else None
            })
            
        return JsonResponse({'results': results})
        
    return JsonResponse({'results': []})

def get_youtube_trailer_url(videos, title=""):
    # 1. Prefer an official YouTube Trailer
    for video in videos:
        if video.get('site') == 'YouTube' and video.get('type') == 'Trailer' and video.get('official'):
            return f"https://www.youtube.com/watch?v={video['key']}"

    # 2. Fallback to any YouTube Trailer
    for video in videos:
        if video.get('site') == 'YouTube' and video.get('type') == 'Trailer':
            return f"https://www.youtube.com/watch?v={video['key']}"

    # 3. Fallback to any YouTube video (e.g., Teaser)
    for video in videos:
        if video.get('site') == 'YouTube':
            return f"https://www.youtube.com/watch?v={video['key']}"

    # 4. Final fallback: YouTube search if TMDB has no video uploaded
    query = quote_plus(f"{title} official trailer".strip())
    return f"https://www.youtube.com/results?search_query={query}"

def movie_detail(request, movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={settings.TMDB_API_KEY}&language=en-US&append_to_response=credits,videos"
    response = requests.get(url)

    if response.status_code == 200:
        movie = response.json()
        videos = movie.get('videos', {}).get('results', [])
        trailer_url = get_youtube_trailer_url(videos, movie.get('title', ''))
    else:
        movie = None
        trailer_url = None

    in_watchlist = False
    user_review = None
    reviews = Review.objects.filter(movie_id=movie_id).select_related('user').order_by('-created_at')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']

    if request.user.is_authenticated and movie:
        in_watchlist = Watchlist.objects.filter(user=request.user, movie_id=movie_id).exists()
        user_review = reviews.filter(user=request.user).first()

    return render(request, 'movies/movie_detail.html', {
        'movie': movie, 
        'in_watchlist': in_watchlist,
        'trailer_url': trailer_url,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'user_review': user_review,
    })

def watch_trailer(request, movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={settings.TMDB_API_KEY}&language=en-US&append_to_response=videos"
    response = requests.get(url)

    if response.status_code == 200:
        movie = response.json()
        videos = movie.get('videos', {}).get('results', [])
        trailer_url = get_youtube_trailer_url(videos, movie.get('title', ''))
        return redirect(trailer_url)

    return redirect('home')

@login_required(login_url='login')
def remove_from_watchlist(request, movie_id):
    Watchlist.objects.filter(user=request.user, movie_id=movie_id).delete()
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    if next_url:
        return redirect(next_url)
    return redirect('movie_detail', movie_id=movie_id)

@login_required(login_url='login')
def add_review(request, movie_id):
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()
        if 1 <= rating <= 5 and comment:
            Review.objects.update_or_create(
                user=request.user,
                movie_id=movie_id,
                defaults={'rating': rating, 'comment': comment}
            )
    return redirect('movie_detail', movie_id=movie_id)


@login_required(login_url='login')
def delete_review(request, review_id):
    if request.method == 'POST':
        review = Review.objects.filter(id=review_id, user=request.user).first()
        if review:
            movie_id = review.movie_id
            review.delete()
            return redirect('movie_detail', movie_id=movie_id)
    return redirect('movie_detail', movie_id=movie_id)

@login_required(login_url='login')
def user_profile(request):
    watchlist_count = Watchlist.objects.filter(user=request.user).count()
    reviews_count = Review.objects.filter(user=request.user).count()

    return render(request, 'movies/user_profile.html', {
        'watchlist_count': watchlist_count,
        'reviews_count': reviews_count,
    })


@login_required(login_url='login')
def delete_account(request):
    if request.method == 'POST':
        password = request.POST.get('password', '')
        if request.user.check_password(password):
            user = request.user
            logout(request)
            user.delete()
            return redirect('home')
        else:
            watchlist_count = Watchlist.objects.filter(user=request.user).count()
            reviews_count = Review.objects.filter(user=request.user).count()
            return render(request, 'movies/user_profile.html', {
                'watchlist_count': watchlist_count,
                'reviews_count': reviews_count,
                'delete_error': 'Incorrect password. Account was not deleted.',
            })

    return redirect('user_profile')