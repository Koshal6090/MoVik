# 🎬 MoVik

**MoVik** is a modern, dark-themed movie discovery and personal watchlist web application built with **Django**, **Tailwind CSS**, and **The Movie Database (TMDB) API**. Designed around a sleek cinema-inspired aesthetic, it pairs deep charcoal surfaces (`#141212`), frosted glassmorphism panels, and warm orange accents (`#ff6a1a`) with fast, interactive browsing across desktop and mobile devices.

---

## ✨ Key Features

### 1. Auto-Cycling Cinematic Hero Banner
* Full-viewport featured movie backdrop slider with smooth opacity transitions every 6 seconds.
* Interactive slide indicator dots for manual navigation.
* Direct **Watch Trailer** action and **More Info** link routing straight to the active movie's detail page.

### 2. Curated Horizontal Movie Carousels
* Smooth-scrolling horizontal rows for **Trending Now** and **New This Week**.
* Centered circular navigation controls that appear on hover for effortless desktop scrolling.
* Consistent movie cards displaying poster art, TMDB rating badges, release years, and subtle hover elevation effects.

### 3. Real-Time Live Search & Full Results Grid
* **Debounced AJAX Autocomplete:** Typing in the navbar search bar queries `/search/suggestions/` in real time (with a 300ms debounce) and displays instant poster thumbnails, titles, and release years.
* **Full Search Results Page:** Submitting a query renders a responsive multi-column grid (up to 6 columns on wide screens) with rating badges and graceful empty-state handling.

### 4. Rich Movie Detail Pages & Full Cast Strip
* Full-bleed movie backdrop with layered dark gradients, high-resolution poster, TMDB rating score, runtime, genres, and complete synopsis.
* **Scrollable Full Cast Section:** Displays all cast members returned by TMDB with lazy-loaded actor portraits, character names, and horizontal scroll arrow controls.

### 5. One-Click YouTube Trailer Integration
* Smart backend video resolver (`get_youtube_trailer_url`) that inspects TMDB's `videos` endpoint and prioritizes:
  1. Official YouTube Trailers
  2. Any available YouTube Trailer
  3. YouTube Teasers or clips
  4. Automatic YouTube trailer search fallback if no video key is listed on TMDB
* Opens trailers cleanly in a new browser tab.

### 6. Personal Watchlist Management
* Authenticated users can add or remove movies directly from any movie detail page without losing their place on the page.
* Dedicated **Watchlist** page (`/watchlist/`) displaying the user's saved movie count in a responsive card grid with one-click removal buttons.

### 7. Community Reviews & Interactive 5-Star Ratings
* Authenticated users can submit, update, or delete their own reviews and 1–5 star ratings on any movie detail page.
* Interactive hover-and-click star selector built with vanilla JavaScript.
* Live **Community Score** average calculated via Django ORM aggregation (`Avg`) alongside user avatars and relative timestamps.

### 8. Authentication & User Account Dashboard
* Custom dark-glassmorphism **Login** and **Register** pages with a distraction-free navbar (search bar automatically hidden on auth routes).
* **User Profile Dashboard (`/account/`):** Displays member join date, last login timestamp, total saved watchlist movies, total posted reviews, and a **Danger Zone** with password-verified permanent account deletion.

---

## 🛠️ Tech Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Backend** | Python 3, Django (MTV Architecture, Django ORM, Django Authentication) |
| **Frontend** | HTML5, Tailwind CSS (CDN), Vanilla JavaScript (Fetch API, DOM Manipulation) |
| **External API** | The Movie Database (TMDB) REST API (`credits` & `videos` appended endpoints) |
| **HTTP & Config** | `requests` (API communication), `python-dotenv` (environment variable management) |
| **Database** | SQLite (`db.sqlite3`) |

---

## 📁 Project Structure

```text
MoVik/
├── manage.py
├── requirements.txt
├── .gitignore
├── .env                          # Stores TMDB_API_KEY (excluded from Git)
├── movik/                        # Main Django project configuration
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── movies/                       # Core application
    ├── migrations/
    ├── templates/
    │   ├── movies/
    │   │   ├── base.html         # Floating glassmorphism navbar, footer & live search JS
    │   │   ├── home.html         # Auto-cycling hero banner & horizontal movie rows
    │   │   ├── movie_detail.html # Backdrop, trailer link, watchlist toggle, cast & reviews
    │   │   ├── search_results.html
    │   │   ├── watchlist.html
    │   │   └── user_profile.html # Account details, stats & password-confirmed deletion
    │   └── registration/
    │       ├── login.html
    │       └── register.html
    ├── admin.py
    ├── models.py                 # Watchlist & Review models
    ├── urls.py
    └── views.py                  # TMDB API integration, search, watchlist, reviews & auth
```

---

## 🔗 Key Routes

| Route | View | Description |
| :--- | :--- | :--- |
| `/` | `home` | Landing page with hero slider and curated movie carousels |
| `/search/` | `search` | Full grid view of movie search results |
| `/search/suggestions/` | `search_suggestions` | JSON endpoint powering live navbar autocomplete |
| `/movie/<int:movie_id>/` | `movie_detail` | Full movie details, cast strip, watchlist button, and reviews |
| `/movie/<int:movie_id>/trailer/` | `watch_trailer` | Resolves and redirects to the official YouTube trailer |
| `/movie/<int:movie_id>/review/` | `add_review` | Creates or updates a user's star rating and review |
| `/watchlist/` | `view_watchlist` | Displays the logged-in user's saved movie collection |
| `/account/` | `user_profile` | Displays user stats, account details, and account deletion |
| `/accounts/login/` & `/register/` | `login` / `register` | User authentication and registration |

---

## 🚀 Local Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/Koshal/MoVik.git](https://github.com/Koshal6090/MoVik.git)
cd MoVik
```

### 2. Create and Activate a Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory (next to `manage.py`) and add your TMDB API key:
```env
TMDB_API_KEY=your_tmdb_api_key_here
```
*(You can generate a free API key from your [TMDB Account Settings](https://www.themoviedb.org/settings/api)).*

### 5. Apply Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create an Admin Account (Optional)
```bash
python manage.py createsuperuser
```

### 7. Start the Development Server
```bash
python manage.py runserver
```
Open `http://127.0.0.1:8000/` in your browser to explore **MoVik**.

---

## 🔮 Future Enhancements
* **In-App Trailer Modal:** Embed YouTube iframes inside a glassmorphism overlay modal alongside external tab playback.
* **Genre Filtering & Dedicated Category Pages:** Browse movies by Action, Sci-Fi, Thriller, Comedy, and Animation with pagination.
* **Password Change Flow:** Allow users to update their password directly from the `/account/` dashboard.

---

## 👨‍💻 Author
Developed by **Koshal** — Built with Python, Django, Tailwind CSS, and the TMDB API.