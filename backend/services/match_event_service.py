from datetime import datetime, timezone
from threading import Lock

from schemas.match import ActionResponse, MatchAction, MatchPlayer


class MatchEventService:
    def __init__(self) -> None:
        self._latest_action: ActionResponse | None = None
        self._next_id = 1
        self._lock = Lock()

    def save_action(
        self,
        player: MatchPlayer,
        action: MatchAction,
    ) -> ActionResponse:
        with self._lock:
            latest_action = ActionResponse(
                id=self._next_id,
                player=player,
                action=action,
                timestamp=datetime.now(timezone.utc),
            )

            self._latest_action = latest_action
            self._next_id += 1

            return latest_action

    def get_latest_action(self) -> ActionResponse | None:
        with self._lock:
            return self._latest_action


match_event_service = MatchEventService()
