import streamlit as st
import requests
import json
from datetime import datetime
import time

# Configure page
st.set_page_config(
    page_title="🎬 CineScope - Movie Discovery",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for cinematic UI
st.markdown("""
<style>
    /* Main background with movie theater ambiance */
    .main {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        color: white;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #0f0f23 0%, #16213e 100%);
    }
    
    /* Movie card styling */
    .movie-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 20px;
        margin: 15px 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        transition: all 0.3s ease;
    }
    
    .movie-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px 0 rgba(31, 38, 135, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.4);
    }
    
    /* Search bar styling */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.1);
        border: 2px solid rgba(255, 255, 255, 0.3);
        border-radius: 25px;
        color: white;
        padding: 15px 20px;
        font-size: 16px;
    }
    
    .stTextInput > div > div > input:focus {
        border: 2px solid #e50914;
        box-shadow: 0 0 20px rgba(229, 9, 20, 0.3);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(45deg, #e50914, #f40612);
        color: white;
        border-radius: 25px;
        border: none;
        padding: 12px 30px;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(229, 9, 20, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(229, 9, 20, 0.5);
        background: linear-gradient(45deg, #f40612, #e50914);
    }
    
    /* Rating stars */
    .rating {
        color: #ffd700;
        font-size: 20px;
    }
    
    /* Genre tags */
    .genre-tag {
        background: rgba(229, 9, 20, 0.8);
        color: white;
        padding: 5px 12px;
        border-radius: 15px;
        margin: 3px;
        display: inline-block;
        font-size: 12px;
        font-weight: bold;
    }
    
    /* Header styling */
    .main-header {
        text-align: center;
        padding: 30px;
        background: rgba(229, 9, 20, 0.1);
        border-radius: 20px;
        margin-bottom: 30px;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(229, 9, 20, 0.3);
    }
    
    /* Watchlist styling */
    .watchlist-item {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 10px;
        margin: 5px 0;
        border-left: 4px solid #e50914;
    }
    
    /* Loading animation */
    .loading {
        text-align: center;
        font-size: 20px;
        color: #e50914;
    }
    
    /* Success/Error messages */
    .stSuccess {
        background: rgba(0, 255, 0, 0.1);
        border: 1px solid rgba(0, 255, 0, 0.3);
        border-radius: 10px;
    }
    
    .stError {
        background: rgba(255, 0, 0, 0.1);
        border: 1px solid rgba(255, 0, 0, 0.3);
        border-radius: 10px;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 10px 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(45deg, #e50914, #f40612);
        border: 1px solid #e50914;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'watchlist' not in st.session_state:
    st.session_state.watchlist = []
if 'favorites' not in st.session_state:
    st.session_state.favorites = []
if 'search_results' not in st.session_state:
    st.session_state.search_results = []
if 'selected_movie' not in st.session_state:
    st.session_state.selected_movie = None

# TMDB API configuration
TMDB_API_KEY = "17bd335634d550a07c94926f178d6cff"  # ⚠️ REPLACE THIS WITH YOUR ACTUAL API KEY
TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500/poster_path"

def search_movies(query):
    """Search for movies using TMDB API"""
    if TMDB_API_KEY == "your_api_key_here":
        st.error("⚠️ Please add your TMDB API key to enable movie search!")
        return []
    
    try:
        url = f"{TMDB_BASE_URL}/search/movie"
        params = {
            "api_key": TMDB_API_KEY,
            "query": query,
            "language": "en-US",
            "page": 1
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        movies = []
        
        for movie in data.get("results", [])[:10]:  # Limit to 10 results
            movies.append({
                "id": movie["id"],
                "title": movie["title"],
                "overview": movie.get("overview", "No description available"),
                "release_date": movie.get("release_date", "Unknown"),
                "vote_average": movie.get("vote_average", 0),
                "poster_path": movie.get("poster_path", ""),
                "genre_ids": movie.get("genre_ids", []),
                "genres": get_movie_genres(movie.get("genre_ids", []))
            })
        
        return movies
        
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Error fetching movies: {str(e)}")
        return []
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
        return []

def get_trending_movies():
    """Get trending movies from TMDB"""
    if TMDB_API_KEY == "your_api_key_here":
        # Return demo data if no API key
        return [
            {
                "id": 1,
                "title": "The Matrix",
                "overview": "A computer programmer discovers that reality as he knows it is a simulation.",
                "release_date": "1999-03-31",
                "vote_average": 8.7,
                "poster_path": "/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg",
                "genre_ids": [28, 878],
                "genres": ["Action", "Sci-Fi"]
            },
            {
                "id": 2,
                "title": "Inception",
                "overview": "A thief who steals corporate secrets through dream-sharing technology.",
                "release_date": "2010-07-16",
                "vote_average": 8.8,
                "poster_path": "/9gk7adHYeDvHkCSEqAvQNLV5Uge.jpg",
                "genre_ids": [28, 878, 53],
                "genres": ["Action", "Sci-Fi", "Thriller"]
            },
            {
                "id": 3,
                "title": "Interstellar",
                "overview": "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival.",
                "release_date": "2014-11-07",
                "vote_average": 8.6,
                "poster_path": "/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
                "genre_ids": [18, 878],
                "genres": ["Drama", "Sci-Fi"]
            }
        ]
    
    try:
        url = f"{TMDB_BASE_URL}/trending/movie/week"
        params = {
            "api_key": TMDB_API_KEY,
            "language": "en-US"
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        movies = []
        
        for movie in data.get("results", [])[:9]:  # Limit to 9 for grid layout
            movies.append({
                "id": movie["id"],
                "title": movie["title"],
                "overview": movie.get("overview", "No description available"),
                "release_date": movie.get("release_date", "Unknown"),
                "vote_average": movie.get("vote_average", 0),
                "poster_path": movie.get("poster_path", ""),
                "genre_ids": movie.get("genre_ids", []),
                "genres": get_movie_genres(movie.get("genre_ids", []))
            })
        
        return movies
        
    except Exception as e:
        st.error(f"❌ Error fetching trending movies: {str(e)}")
        return []

def get_movie_genres(genre_ids):
    """Convert genre IDs to genre names"""
    genre_map = {
        28: "Action", 12: "Adventure", 16: "Animation", 35: "Comedy",
        80: "Crime", 99: "Documentary", 18: "Drama", 10751: "Family",
        14: "Fantasy", 36: "History", 27: "Horror", 10402: "Music",
        9648: "Mystery", 10749: "Romance", 878: "Sci-Fi", 10770: "TV Movie",
        53: "Thriller", 10752: "War", 37: "Western"
    }
    
    return [genre_map.get(genre_id, "Unknown") for genre_id in genre_ids if genre_id in genre_map]

def get_movie_details(movie_id):
    """Get detailed movie information"""
    for movie in MOCK_MOVIES:
        if movie["id"] == movie_id:
            return movie
    return None

def format_rating(rating):
    """Format rating with stars"""
    stars = "⭐" * int(rating / 2)
    return f"{stars} {rating}/10"

def add_to_watchlist(movie):
    """Add movie to watchlist"""
    if movie not in st.session_state.watchlist:
        st.session_state.watchlist.append(movie)
        return True
    return False

def add_to_favorites(movie):
    """Add movie to favorites"""
    if movie not in st.session_state.favorites:
        st.session_state.favorites.append(movie)
        return True
    return False

# Header
st.markdown("""
<div class="main-header">
    <h1>🎬 CineScope</h1>
    <h3>Discover Amazing Movies</h3>
    <p style="font-size: 16px; margin: 15px 0; opacity: 0.8;">
        Your ultimate movie discovery platform - Search, explore, and curate your perfect watchlist
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🎭 Navigation")
    
    # Quick stats
    st.markdown(f"""
    <div style="background: rgba(229, 9, 20, 0.1); padding: 15px; border-radius: 10px; margin: 10px 0;">
        <p><strong>📋 Watchlist:</strong> {len(st.session_state.watchlist)} movies</p>
        <p><strong>❤️ Favorites:</strong> {len(st.session_state.favorites)} movies</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Genre filters
    st.markdown("### 🎪 Quick Genres")
    genres = ["Action", "Comedy", "Drama", "Horror", "Sci-Fi", "Romance", "Thriller", "Animation"]
    
    for genre in genres:
        if st.button(f"🎬 {genre}", key=f"genre_{genre}"):
            st.session_state.search_results = search_movies(genre.lower())
            st.rerun()
    
    st.markdown("---")
    
    # API Key notice
    st.markdown("""
    ### 🔑 Setup Instructions
    1. Get free API key from [TMDB](https://www.themoviedb.org/)
    2. Replace `your_api_key_here` in code
    3. Currently showing demo data
    """)

# Main content tabs
tab1, tab2, tab3, tab4 = st.tabs(["🔍 Search", "🔥 Trending", "📋 Watchlist", "❤️ Favorites"])

with tab1:
    st.markdown("## 🔍 Search Movies")
    
    # Search interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input(
            "",
            placeholder="🎬 Search for movies, actors, directors...",
            key="search_input"
        )
    
    with col2:
        search_button = st.button("🔍 Search", type="primary")
    
    # Search results
    if search_button and search_query:
        with st.spinner("🎬 Searching movies..."):
            st.session_state.search_results = search_movies(search_query)
            time.sleep(1)  # Simulate API delay
    
    # Display search results
    if st.session_state.search_results:
        st.markdown("### 🎯 Search Results")
        
        for movie in st.session_state.search_results:
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                # Movie poster placeholder
                st.markdown(f"""
                <div style="background: linear-gradient(45deg, #e50914, #f40612); 
                           height: 200px; border-radius: 10px; display: flex; 
                           align-items: center; justify-content: center; color: white; font-size: 24px;">
                    🎬
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="movie-card">
                    <h3>🎬 {movie['title']}</h3>
                    <p><strong>📅 Release:</strong> {movie['release_date']}</p>
                    <p><strong>⭐ Rating:</strong> {format_rating(movie['vote_average'])}</p>
                    <p><strong>🎭 Genres:</strong> {', '.join(movie['genres'])}</p>
                    <p><strong>📖 Plot:</strong> {movie['overview'][:150]}...</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                if st.button("➕ Watchlist", key=f"watch_{movie['id']}"):
                    if add_to_watchlist(movie):
                        st.success("Added to watchlist!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.warning("Already in watchlist!")
                
                if st.button("❤️ Favorite", key=f"fav_{movie['id']}"):
                    if add_to_favorites(movie):
                        st.success("Added to favorites!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.warning("Already in favorites!")
                
                if st.button("🎥 Details", key=f"details_{movie['id']}"):
                    st.session_state.selected_movie = movie
                    st.rerun()

with tab2:
    st.markdown("## 🔥 Trending Movies")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        time_window = st.selectbox("📅 Time Period", ["Today", "This Week", "This Month"])
    
    with col2:
        movie_type = st.selectbox("🎭 Type", ["All", "Popular", "Top Rated", "Upcoming"])
    
    with col3:
        if st.button("🔄 Refresh", type="secondary"):
            st.rerun()
    
    # Display trending movies
    trending_movies = get_trending_movies()
    
    st.markdown("### 🌟 Currently Trending")
    
    # Create grid layout for movies
    cols = st.columns(3)
    
    for idx, movie in enumerate(trending_movies):
        with cols[idx % 3]:
            st.markdown(f"""
            <div class="movie-card">
                <div style="background: linear-gradient(45deg, #e50914, #f40612); 
                           height: 180px; border-radius: 10px; display: flex; 
                           align-items: center; justify-content: center; color: white; 
                           font-size: 20px; margin-bottom: 15px;">
                    🎬
                </div>
                <h4>{movie['title']}</h4>
                <p style="color: #ffd700;">⭐ {movie['vote_average']}/10</p>
                <p style="font-size: 12px; opacity: 0.8;">{movie['overview'][:80]}...</p>
            </div>
            """, unsafe_allow_html=True)
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("➕", key=f"trend_watch_{movie['id']}", help="Add to Watchlist"):
                    add_to_watchlist(movie)
                    st.success("Added!")
            with col_b:
                if st.button("❤️", key=f"trend_fav_{movie['id']}", help="Add to Favorites"):
                    add_to_favorites(movie)
                    st.success("Added!")

with tab3:
    st.markdown("## 📋 My Watchlist")
    
    if st.session_state.watchlist:
        st.markdown(f"### 🎬 You have {len(st.session_state.watchlist)} movies to watch!")
        
        for idx, movie in enumerate(st.session_state.watchlist):
            col1, col2, col3 = st.columns([1, 4, 1])
            
            with col1:
                st.markdown(f"""
                <div style="background: linear-gradient(45deg, #667eea, #764ba2); 
                           height: 120px; border-radius: 8px; display: flex; 
                           align-items: center; justify-content: center; color: white; font-size: 18px;">
                    🎬
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="watchlist-item">
                    <h4>🎭 {movie['title']}</h4>
                    <p><strong>📅</strong> {movie['release_date']} | <strong>⭐</strong> {movie['vote_average']}/10</p>
                    <p style="font-size: 14px; opacity: 0.9;">{movie['overview'][:100]}...</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                if st.button("🗑️", key=f"remove_watch_{idx}", help="Remove from Watchlist"):
                    st.session_state.watchlist.pop(idx)
                    st.success("Removed!")
                    st.rerun()
                
                if st.button("▶️", key=f"play_watch_{idx}", help="Mark as Watched"):
                    st.balloons()
                    st.success("Great choice! 🍿")
    else:
        st.markdown("""
        <div style="text-align: center; padding: 50px; opacity: 0.6;">
            <h2>📽️ Your watchlist is empty</h2>
            <p>Search for movies and add them to your watchlist!</p>
        </div>
        """, unsafe_allow_html=True)

with tab4:
    st.markdown("## ❤️ My Favorites")
    
    if st.session_state.favorites:
        st.markdown(f"### 🌟 Your {len(st.session_state.favorites)} favorite movies!")
        
        for idx, movie in enumerate(st.session_state.favorites):
            col1, col2, col3 = st.columns([1, 4, 1])
            
            with col1:
                st.markdown(f"""
                <div style="background: linear-gradient(45deg, #ffd700, #ff8c00); 
                           height: 120px; border-radius: 8px; display: flex; 
                           align-items: center; justify-content: center; color: white; font-size: 18px;">
                    ⭐
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div style="background: rgba(255, 215, 0, 0.1); border-radius: 10px; 
                           padding: 15px; border-left: 4px solid #ffd700;">
                    <h4>⭐ {movie['title']}</h4>
                    <p><strong>📅</strong> {movie['release_date']} | <strong>🎭</strong> {', '.join(movie['genres'])}</p>
                    <p style="font-size: 14px; opacity: 0.9;">{movie['overview'][:100]}...</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                if st.button("💔", key=f"remove_fav_{idx}", help="Remove from Favorites"):
                    st.session_state.favorites.pop(idx)
                    st.success("Removed!")
                    st.rerun()
                
                if st.button("🎬", key=f"rewatch_fav_{idx}", help="Watch Again"):
                    st.balloons()
                    st.success("Enjoy your favorite! 🍿")
    else:
        st.markdown("""
        <div style="text-align: center; padding: 50px; opacity: 0.6;">
            <h2>💝 No favorites yet</h2>
            <p>Mark movies as favorites to see them here!</p>
        </div>
        """, unsafe_allow_html=True)

# Movie details modal
if st.session_state.selected_movie:
    movie = st.session_state.selected_movie
    
    st.markdown("---")
    st.markdown("## 🎬 Movie Details")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(45deg, #e50914, #f40612); 
                   height: 300px; border-radius: 15px; display: flex; 
                   align-items: center; justify-content: center; color: white; font-size: 30px;">
            🎬
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="movie-card">
            <h2>🎭 {movie['title']}</h2>
            <p><strong>📅 Release Date:</strong> {movie['release_date']}</p>
            <p><strong>⭐ Rating:</strong> {format_rating(movie['vote_average'])}</p>
            <p><strong>🎪 Genres:</strong> {', '.join(movie['genres'])}</p>
            <p><strong>📖 Overview:</strong></p>
            <p style="line-height: 1.6; margin-top: 10px;">{movie['overview']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            if st.button("➕ Add to Watchlist", key="detail_watchlist"):
                if add_to_watchlist(movie):
                    st.success("Added to watchlist!")
                else:
                    st.warning("Already in watchlist!")
        
        with col_b:
            if st.button("❤️ Add to Favorites", key="detail_favorites"):
                if add_to_favorites(movie):
                    st.success("Added to favorites!")
                else:
                    st.warning("Already in favorites!")
        
        with col_c:
            if st.button("🔙 Back to Search", key="back_search"):
                st.session_state.selected_movie = None
                st.rerun()

# Footer with movie quotes
st.markdown("---")

quotes = [
    "🎬 'Here's looking at you, kid.' - Casablanca",
    "🚀 'May the Force be with you.' - Star Wars",
    "🏃 'Run, Forrest, run!' - Forrest Gump",
    "🦈 'We're gonna need a bigger boat.' - Jaws",
    "🎭 'I'll be back.' - The Terminator"
]

current_quote = quotes[datetime.now().second % len(quotes)]

st.markdown(f"""
<div style="text-align: center; padding: 20px; background: rgba(255, 255, 255, 0.05); 
           border-radius: 15px; margin: 20px 0;">
    <p style="font-size: 16px; font-style: italic; color: #ffd700;">{current_quote}</p>
    <p style="opacity: 0.7; margin-top: 10px;">🎬 CineScope - Your Movie Discovery Companion | Built with ❤️</p>
</div>
""", unsafe_allow_html=True)

# Auto-load trending movies on first visit
if not st.session_state.search_results and 'initial_load' not in st.session_state:
    st.session_state.search_results = get_trending_movies()
    st.session_state.initial_load = True