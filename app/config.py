"""Configurazione dell'app, letta da variabili d'ambiente (o dal file .env in locale)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Ogni attributo corrisponde a una variabile d'ambiente con lo stesso nome in MAIUSCOLO."""

    # Legge .env se esiste; ignora variabili sconosciute invece di dare errore.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    tmdb_api_key: str = ""
    database_url: str = "sqlite:///./cinemood.db"
    # Vuoto di proposito: in produzione va impostato, mai scritto nel codice.
    secret_key: str = ""
    # Posizione di default per il meteo (Roma). Cambiala nel tuo .env.
    home_lat: float = 41.9028
    home_lon: float = 12.4964


@lru_cache
def get_settings() -> Settings:
    """Crea le impostazioni una sola volta e riusa lo stesso oggetto."""
    return Settings()
