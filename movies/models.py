from django.db import models
from django.contrib.auth.models import User # Django's built-in user system

class Watchlist(models.Model):
    # Foreign Key means "Link this row to a specific user"
    # on_delete=models.CASCADE means if the user deletes their account, delete their watchlist too
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # We only save the TMDB ID, not the whole movie!
    movie_id = models.IntegerField()
    
    # Automatically records when they added it
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s watchlist: Movie {self.movie_id}"

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    movie_id = models.IntegerField()
    comment = models.TextField()
    rating = models.IntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.user.username} for Movie {self.movie_id} ({self.rating}/5)"