from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Survey Solutions
    ss_server_url: str
    ss_api_prefix: str = "/primary"
    ss_workspace: str = "Default Workspace"
    ss_username: str
    ss_password: str

    # MySQL (Railway)
    db_host: str
    db_port: int = 3306
    db_name: str
    db_user: str
    db_password: str

    # CORS (plusieurs origines possibles, séparées par des virgules :
    # ex. "http://localhost:5173,https://mon-site.netlify.app")
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def frontend_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_origin.split(",") if origin.strip()]

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def ss_full_url(self) -> str:
        # ssaw.Client attend l'URL racine du serveur (sans le préfixe workspace)
        return self.ss_server_url


settings = Settings()
