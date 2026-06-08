from app.data.mock_stock_data import USER_PREFERENCES
from app.schemas.stock import UserPreferences


class UserPreferencesRepository:
    def get_preferences(self, user_id: str | None) -> UserPreferences:
        if user_id and user_id in USER_PREFERENCES:
            return USER_PREFERENCES[user_id]
        return USER_PREFERENCES["guest"]
