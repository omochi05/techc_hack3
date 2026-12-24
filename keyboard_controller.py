"""
キーボード操作でパンチ・コンボ・ガードをバックエンドへ送るスクリプト。

グローブセンサーの代わりに、1台のキーボードで2人分を操作する。

    playerA: A = パンチ / S = コンボ / D = ガード
    playerB: ← = パンチ / ↓ = コンボ / → = ガード
    Esc    : スクリプトを終了

使い方:
    pip install pynput requests
    python keyboard_controller.py

※ キー入力はPC全体で拾うので、ブラウザを前面にしたままで操作できる。
※ 日本語入力(IME)がオンだと A/S/D が拾えないことがあるので、オフにして使う。
"""

from typing import Literal

import requests
from pynput import keyboard


# ==================================================
# 設定
# ==================================================

FASTAPI_BASE_URL = "http://127.0.0.1:8000"

ACTION_URL = f"{FASTAPI_BASE_URL}/api/matches/action"

# 送信が詰まってもキー入力が止まり続けないよう、短めにする
REQUEST_TIMEOUT = 0.5

MatchPlayer = Literal["playerA", "playerB"]
MatchAction = Literal["punch", "combo", "guard"]

# キーの名前 → (どのプレイヤーの, どの操作か)
KEY_BINDINGS: dict[str, tuple[MatchPlayer, MatchAction]] = {
    "a": ("playerA", "punch"),
    "s": ("playerA", "combo"),
    "d": ("playerA", "guard"),
    "left": ("playerB", "punch"),
    "down": ("playerB", "combo"),
    "right": ("playerB", "guard"),
}

EXIT_KEY_NAME = "esc"


# ==================================================
# キーの名前を取り出す
# ==================================================

def get_key_name(
    key: keyboard.Key | keyboard.KeyCode | None,
) -> str | None:
    """
    pynput のキーを、KEY_BINDINGS で使う名前に変換する。

    文字キー(KeyCode)は key.char に文字が入っている。
    Shift や CapsLock で大文字になっても同じ扱いにするため小文字にそろえる。
    矢印キーや Esc(Key)は key.name に "left" や "esc" が入っている。
    """

    if isinstance(key, keyboard.KeyCode):
        if key.char is None:
            return None
        return key.char.lower()

    if isinstance(key, keyboard.Key):
        return key.name

    return None


# ==================================================
# バックエンドへ送信
# ==================================================

def send_action(
    player: MatchPlayer,
    action: MatchAction,
) -> None:
    """
    操作をバックエンドの /api/matches/action へ送る。
    """

    payload = {
        "player": player,
        "action": action,
    }

    try:
        response = requests.post(
            ACTION_URL,
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        print(f"✅ 送信: {player} {action}")

    except requests.ConnectionError:
        print(
            "❌ バックエンドへ接続できませんでした。"
            "起動しているか確認してください"
        )

    except requests.Timeout:
        print("❌ バックエンドへの送信がタイムアウトしました")

    except requests.HTTPError as error:
        print(f"❌ バックエンドがエラーを返しました: {error}")


# ==================================================
# キー入力の処理
# ==================================================

# 今押されているキーの名前。押しっぱなしのキーリピートを無視するために使う
pressed_keys: set[str] = set()


def on_press(
    key: keyboard.Key | keyboard.KeyCode | None,
) -> bool | None:
    key_name = get_key_name(key)

    if key_name is None:
        return None

    if key_name == EXIT_KEY_NAME:
        print("🛑 キーボード操作を終了します")
        # False を返すと pynput のリスナーが止まる
        return False

    # すでに押されている(=キーリピート)なら送らない
    if key_name in pressed_keys:
        return None

    pressed_keys.add(key_name)

    binding = KEY_BINDINGS.get(key_name)

    if binding is None:
        return None

    player, action = binding
    send_action(player, action)

    return None


def on_release(
    key: keyboard.Key | keyboard.KeyCode | None,
) -> None:
    key_name = get_key_name(key)

    if key_name is None:
        return

    # 離したので、次に押したときはまた送れるようにする
    pressed_keys.discard(key_name)


# ==================================================
# メイン処理
# ==================================================

def start_keyboard_controller() -> None:
    print(f"🌐 送信先: {ACTION_URL}")
    print("🎮 playerA: A=パンチ / S=コンボ / D=ガード")
    print("🎮 playerB: ←=パンチ / ↓=コンボ / →=ガード")
    print("終了する場合は Esc を押してください")

    with keyboard.Listener(
        on_press=on_press,
        on_release=on_release,
    ) as listener:
        listener.join()


if __name__ == "__main__":
    start_keyboard_controller()
