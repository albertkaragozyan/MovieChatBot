import os
import asyncio
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w500"

def search_movies(query):
    url = f"{TMDB_URL}/search/movie"
    params = {
        "api_key": TMDB_API_KEY,
        "query": query,
        "language": "en-US"
    }
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json().get("results", [])

def get_popular_movies():
    url = f"{TMDB_URL}/movie/popular"
    params = {
        "api_key": TMDB_API_KEY,
        "language": "en-US"
    }
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json().get("results", [])

def get_movies_by_genre(genre_id):
    url = f"{TMDB_URL}/discover/movie"
    params = {
        "api_key": TMDB_API_KEY,
        "with_genres": genre_id,
        "sort_by": "vote_average.desc",
        "vote_count.gte": 100,
        "language": "en-US"
    }
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json().get("results", [])

def get_themed_movies(keyword):
    return search_movies(keyword)

def get_top_rated_movies():
    url = f"{TMDB_URL}/movie/top_rated"
    params = {
        "api_key": TMDB_API_KEY,
        "language": "en-US"
    }
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json().get("results", [])

def format_movie(movie):
    title = movie.get("title", "Unknown")
    release_date = movie.get("release_date", "Unknown")
    rating = movie.get("vote_average", 0)
    overview = movie.get("overview", "No description available.")
    if not release_date:
        release_date = "Unknown"
    if not overview:
        overview = "No description available."
    return (
        f"🎬 {title}\n\n"
        f"📅 Release date: {release_date}\n"
        f"⭐ Rating: {rating}/10\n\n"
        f"📝 {overview}"
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍿 Welcome to Movies AI!\n\n"
        "I can help you discover movies.\n\n"
        "🔎 Send a movie name to search.\n"
        "🔥 /popular - Popular movies\n"
        "❓ /help - Help"
    )

async def help_command(update, context):
    await update.message.reply_text(
        "🍿 MOVIES AI — COMMANDS\n\n"
        "🔎 SEARCH\n"
        "Simply send a movie name.\n\n"
        "🎄 THEMATIC MOVIES\n"
        "/christmas - Christmas movies\n"
        "/halloween - Halloween movies\n"
        "/romance - Romance movies\n\n"
        "🎭 GENRES\n"
        "/comedy - Comedy movies\n"
        "/action - Action movies\n"
        "/scifi - Sci-Fi movies\n"
        "/animation - Animation movies\n"
        "/horror - Horror movies\n\n"
        "⭐ DISCOVER\n"
        "/popular - Popular movies\n"
        "/toprated - Top rated movies\n\n"
        "ℹ️ GENERAL\n"
        "/start - Start Movies AI\n"
        "/help - Show commands"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()
    if not query:
        return
    await update.message.reply_text("🔎 Searching for movies...")
    try:
        movies = await asyncio.to_thread(search_movies, query)
        if not movies:
            await update.message.reply_text(
                "😕 No movies found. Try another name."
            )
            return
        for movie in movies[:5]:
            text = format_movie(movie)
            poster = movie.get("poster_path")
            if poster:
                await update.message.reply_photo(
                    photo=IMAGE_URL + poster,
                    caption=text[:1024]
                )
            else:
                await update.message.reply_text(text[:4000])
    except requests.RequestException as error:
        print("TMDB ERROR:", error)
        await update.message.reply_text(
            "⚠️ Could not connect to TMDB. Try again later."
        )

async def popular(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔥 Loading popular movies...")
    try:
        movies = await asyncio.to_thread(get_popular_movies)
        for movie in movies[:5]:
            text = format_movie(movie)
            poster = movie.get("poster_path")
            if poster:
                await update.message.reply_photo(
                    photo=IMAGE_URL + poster,
                    caption=text[:1024]
                )
            else:
                await update.message.reply_text(text[:4000])
    except requests.RequestException as error:
        print("TMDB ERROR:", error)
        await update.message.reply_text(
            "⚠️ Could not load popular movies."
        )

async def show_movies(update, movies, title):
    if not movies:
        await update.message.reply_text("😕 Ֆիլմեր չգտնվեցին։")
        return
    await update.message.reply_text(title)
    for movie in movies[:5]:
        text = format_movie(movie)
        poster = movie.get("poster_path")
        if poster:
            await update.message.reply_photo(
                photo=IMAGE_URL + poster,
                caption=text[:1024]
            )
        else:
            await update.message.reply_text(text[:4000])

async def christmas(update, context):
    movies = await asyncio.to_thread(get_themed_movies, "Christmas")
    await show_movies(update, movies, "🎄 Christmas Movies")

async def halloween(update, context):
    movies = await asyncio.to_thread(get_themed_movies, "Halloween")
    await show_movies(update, movies, "🎃 Halloween Movies")

async def romance(update, context):
    movies = await asyncio.to_thread(get_movies_by_genre, 10749)
    await show_movies(update, movies, "❤️ Romance Movies")

async def comedy(update, context):
    movies = await asyncio.to_thread(get_movies_by_genre, 35)
    await show_movies(update, movies, "😂 Comedy Movies")

async def action(update, context):
    movies = await asyncio.to_thread(get_movies_by_genre, 28)
    await show_movies(update, movies, "💥 Action Movies")

async def scifi(update, context):
    movies = await asyncio.to_thread(get_movies_by_genre, 878)
    await show_movies(update, movies, "🚀 Sci-Fi Movies")

async def animation(update, context):
    movies = await asyncio.to_thread(get_movies_by_genre, 16)
    await show_movies(update, movies, "🐭 Animation Movies")

async def horror(update, context):
    movies = await asyncio.to_thread(get_movies_by_genre, 27)
    await show_movies(update, movies, "👻 Horror Movies")

async def toprated(update, context):
    movies = await asyncio.to_thread(get_top_rated_movies)
    await show_movies(update, movies, "⭐ Top Rated Movies")

def main():
    if not TELEGRAM_TOKEN or not TMDB_API_KEY:
        raise ValueError("Please check your .env file!")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("popular", popular))
    app.add_handler(CommandHandler("christmas", christmas))
    app.add_handler(CommandHandler("halloween", halloween))
    app.add_handler(CommandHandler("romance", romance))
    app.add_handler(CommandHandler("comedy", comedy))
    app.add_handler(CommandHandler("action", action))
    app.add_handler(CommandHandler("scifi", scifi))
    app.add_handler(CommandHandler("animation", animation))
    app.add_handler(CommandHandler("horror", horror))
    app.add_handler(CommandHandler("toprated", toprated))
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )
    print("🍿 Movies AI is running...")
    app.run_polling()

if __name__ == "__main__":
    main()