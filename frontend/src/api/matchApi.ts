import type {
  MatchStatus,
} from "../types/match";

export type MatchPlayer =
  | "playerA"
  | "playerB";

export type MatchAction =
  | "punch"
  | "combo"
  | "guard";

export type ActionResponse = {
  id: number;
  player: MatchPlayer;
  action: MatchAction;
  timestamp: string;
};

export type LatestActionResponse = {
  latest_action: ActionResponse | null;
};

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  "http://127.0.0.1:8000";

export async function getLatestAction():
Promise<LatestActionResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/matches/latest-action`,
    {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
    },
  );

  if (!response.ok) {
    throw new Error(
      `最新アクションの取得に失敗しました: ${response.status}`,
    );
  }

  return response.json() as Promise<LatestActionResponse>;
}

export async function getMatchStatus():
Promise<MatchStatus> {
  const response = await fetch(
    `${API_BASE_URL}/api/matches/match-status`,
    {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
    },
  );

  if (!response.ok) {
    throw new Error(
      `試合ステータスの取得に失敗しました: ${response.status}`,
    );
  }

  return response.json() as Promise<MatchStatus>;
}