# playlist-bot

Discord bot and FastAPI web dashboard that collects music links from Discord channels, resolves cross-platform equivalents, syncs playlists, and lets members sign in with Discord to view server playlists, vote for tracks, and edit playlists.

## Deploy

```sh
curl -fsSL https://raw.githubusercontent.com/ilgmars/playlist-bot/main/install.sh | bash
```

`install.sh` walks through configuration and writes `.env` before starting Docker Compose:
1. **Discord Bot & OAuth2** (`https://discord.com/developers/applications`: bot token, client ID/secret, OAuth2 redirect URI, and admin user IDs for `BOT_ADMIN_IDS`).
2. **Cloudflare Tunnel (`cloudflared`)** (`https://one.dash.cloudflare.com/`: tunnel token `CF_TUNNEL_TOKEN` and public hostname routing to `http://playlist-bot:8000`).
3. **Spotify & YouTube API credentials** (`https://developer.spotify.com/dashboard`, `https://console.cloud.google.com/apis/library/youtube.googleapis.com`).

## Development

```sh
pip install -e ".[dev]"
python -m ruff check src tests
ROLE=web DB_PATH=dev.db python -m playlistbot
```

Tests run on Jenkins (`pytest` inside the `test` image stage) for every pull request.

## Features

- **Link collection**: detects music links across 12 services (YouTube, YouTube Music, Spotify, Apple Music, SoundCloud, Bandcamp, Deezer, Tidal, Amazon Music, Qobuz, Napster, Pandora).
- **Cross-platform matching**: resolves shared links via Odesli (`song.link`) with rate-limit backoff and Deezer/yt-dlp oEmbed fallbacks.
- **Multi-platform playlists**: open synced playlists or multi-track YouTube/YT Music queues (`/playlists/{platform}`, `GET /api/playlists`), copy Spotify `spotify:track:...` URIs or track links (`GET /api/playlists/{platform}/tracks.txt`), and export `.m3u` files (`GET /api/export.m3u?platform=spotify`).
- **Server-scoped access & playlist editing**: users only see servers and playlists from Discord servers they belong to (`can_user_view_guild`), as reported by Discord at login. Server admins (`MANAGE_GUILD`, `ADMINISTRATOR`, or `BOT_ADMIN_IDS`) can update playlist URLs (`PUT /api/servers/{guild_id}/playlists`), add tracks (`POST /api/servers/{guild_id}/songs`), edit metadata (`PATCH /api/songs/{song_id}`), and delete tracks (`DELETE /api/songs/{song_id}`).
- **Slash commands**: `/playlist-create`, `/playlist-export`, `/playlist-links`, and `/playlist-stats`.
- **Per-server profiles**: per-guild settings (`allowed_channels`, `enabled_platforms`, `auto_sync_playlists`, `thread_card_enabled`, `playlist_prefix`, `playlist_urls`) cached in memory (`get_server_profile_cached`) and configurable from the web dashboard (`GET|PUT /api/servers/{guild_id}/config`).
- **Discord OAuth2 & voting**: sign in via `/auth/discord`, upvote tracks (`POST /api/songs/{song_id}/vote`), and sort by newest or top voted.
- **Storage**: SQLite in WAL mode (`songs`, `dedup`, `threads`, `playlists`, `votes`, `servers`, `guild_channels`, `user_guilds`).

## Environment variables

| Variable | Description |
| --- | --- |
| `DISCORD_TOKEN` | Discord bot token |
| `DISCORD_CHANNEL_IDS` | Comma-separated fallback channel IDs when a guild has no custom profile |
| `DISCORD_CLIENT_ID` | Discord application client ID (OAuth2 login and `/invite` URL) |
| `DISCORD_CLIENT_SECRET` | Discord OAuth2 client secret |
| `DISCORD_REDIRECT_URI` | Optional callback URL (defaults to `<request-origin>/auth/discord/callback`) |
| `BOT_ADMIN_IDS` | Comma-separated Discord user IDs allowed to manage any guild profile |
| `CF_TUNNEL_TOKEN` | Cloudflare Tunnel token (`docker compose --profile cloudflared up -d`) |
| `SESSION_SECRET` | HMAC secret for signing session cookies |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` / `SPOTIFY_REFRESH_TOKEN` | Optional Spotify API credentials (token scopes: `playlist-modify-public playlist-modify-private`) |
| `YOUTUBE_CLIENT_ID` / `YOUTUBE_CLIENT_SECRET` / `YOUTUBE_REFRESH_TOKEN` | Optional YouTube Data API v3 OAuth credentials (token scope: `https://www.googleapis.com/auth/youtube.force-ssl`) |
| `DB_PATH` | SQLite database path (default: `/data/playlistbot.db`) |
| `ROLE` | `web`, `bot` or `all` (default: `all` when `DISCORD_TOKEN` is set, else `web`) |
