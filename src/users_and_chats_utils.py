import os
import json
from datetime import date
import re

LOGS_DIR = "logs"
MODEL_NAME = "qwen3:30b-a3b"
INTENT_CLASSIFICATION_MODEL_PROMPT = 'prompts\IntentClassificationSystemPrompt.txt'
T2SQL_SYETEM_PROMPT = "prompts/T2SQLSystemPrompt.txt"
SELECT_COLUMNS_SYSTEM_PROMPT = "prompts/SelectColumnsSystemPrompt.txt"
TOP_K = 5

def ensure_dir(path):
    """Ensure directory exists."""
    if not os.path.exists(path):
        os.makedirs(path)


def get_user_and_chat():
    """Prompt for username and chat ID."""
    username = input("Enter your username: ").strip()
    chat_id = input("Enter chat ID (e.g., 1, 2, 3): ").strip()
    return username, chat_id


def load_chat_history(user_dir, chat_id):
    """Load existing chat history for user/chat if available."""
    chat_path = os.path.join(user_dir, f"chat_{chat_id}.json")
    if os.path.exists(chat_path):
        with open(chat_path, "r", encoding="utf-8") as f:
            history = json.load(f)
            return history
        
    system_prompt = f"Current Date: {date.today()}\n\n"
    with open(T2SQL_SYETEM_PROMPT, "r", encoding="utf-8") as f:
        system_prompt += f.read()

    return [{"role": "system", "content": system_prompt}]


def save_chat_history(user_dir, chat_id, history):
    """Save chat history as JSON."""
    chat_path = os.path.join(user_dir, f"chat_{chat_id}.json")
    with open(chat_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def get_previous_queries(history, last_n=2):
    previous_queries = "\n".join([
        f"<{i['role']}>\n{i['content']}\n</{i['role']}>\n"
        if i['role'] == 'assistant'
        else f"<{i['role']}>\n" +
            _extract(i) +
            f"\n</{i['role']}>\n"
        for i in history[1:][-2*last_n-1:-1]
    ])
    return previous_queries

def _extract(i):
    try:
        return re.search(r'Natural Language Query:\s*(.*?)\s*Please generate.*?SQL', i['content'], re.DOTALL).group(1).strip()
    except:
        return i['content']