import json
import datetime
import os

DB_FILE = "memory_db.json"

def create_reply_action(short_text: str, long_text: str = None, lang: str = "ru", confidence: str = "high") -> dict:
    """Creates a structured reply action dictionary."""
    if long_text is None:
        long_text = short_text
    return {
        "action": "reply", "language": lang, "text_short": short_text,
        "text_long": long_text, "sources": [], "confidence": confidence
    }

def handle_message(user_message: dict) -> dict:
    """Handles an incoming user message and returns a JSON action."""
    text = user_message.get("text", "").lower()
    original_text = user_message.get("text", "")
    SAVE_KEYWORDS = ["запомни", "сохрани", "/remember"]

    for keyword in SAVE_KEYWORDS:
        if text.startswith(keyword):
            content = original_text[len(keyword):].strip()
            if not content:
                return create_reply_action(
                    short_text="Нечего запоминать.",
                    long_text="Пожалуйста, укажите, что нужно запомнить. Например: 'Запомни купить молоко'."
                )
            return {
                "action": "db_save_memory",
                "payload": {
                    "title": f"Напоминание от {datetime.date.today().isoformat()}",
                    "content": content, "tags": ["general"], "important": True
                }
            }
    return create_reply_action(
        short_text="Ваше сообщение получено.",
        long_text=f"Вы отправили следующее сообщение: \"{original_text}\""
    )

def save_memory_to_db(data: dict, db_file: str = DB_FILE):
    """Saves a memory record to the specified JSON database file."""
    print(f"--- Executing: save_memory_to_db with data: {data['content']} to {db_file} ---")
    if not os.path.exists(db_file):
        with open(db_file, 'w', encoding='utf-8') as f:
            json.dump([], f)

    with open(db_file, 'r+', encoding='utf-8') as f:
        db_data = json.load(f)
        db_data.append(data)
        f.seek(0)
        json.dump(db_data, f, indent=2, ensure_ascii=False)
    print(f"--- Success: Memory saved to {db_file} ---")

def execute_action(action: dict, db_file: str = DB_FILE):
    """Executes a given action by routing it to the correct function."""
    action_type = action.get("action")
    if action_type == "db_save_memory":
        save_memory_to_db(action['payload'], db_file=db_file)
    elif action_type == "reply":
        print(f"--- Executing: reply with short_text: '{action['text_short']}' ---")
    else:
        print(f"--- Warning: Unknown action type '{action_type}' ---")

def main():
    """Main function to simulate the bot's execution loop."""
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)

    test_messages = [
        {"user_id": 123, "text": "Привет, как дела?"},
        {"user_id": 123, "text": "Запомни купить билеты в Берлин"},
        {"user_id": 123, "text": "Сохрани позвонить маме в 8 вечера"},
        {"user_id": 123, "text": "запомни"}
    ]

    for i, message in enumerate(test_messages):
        print(f"\n--- Processing message {i+1}/{len(test_messages)}: '{message['text']}' ---")
        action = handle_message(message)
        print("Generated Action:", json.dumps(action, indent=2, ensure_ascii=False))
        execute_action(action)

if __name__ == "__main__":
    main()
