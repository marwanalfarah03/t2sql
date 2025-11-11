from src.users_and_chats_utils import MODEL_NAME, get_previous_queries, SELECT_COLUMNS_SYSTEM_PROMPT
from src.create_prompts import create_prompts_for_select_columns, create_prompt_for_t2sql
import ollama
import json

with open(SELECT_COLUMNS_SYSTEM_PROMPT, 'r', encoding="utf-8") as f:
    select_columns_system_prompt = f.read()

def get_selected_tables():
    return ["DM_CUSTOMER_DETAIL"]

def t2sql(history):

    previous_queries = get_previous_queries(history)

    tables = get_selected_tables()

    selected_columns = json.loads(
        ollama.chat(
            model=MODEL_NAME, 
            messages = [{"role": "system", "content": select_columns_system_prompt}, 
                        {"role": "user", "content": create_prompts_for_select_columns(
                            tables, 
                            previous_queries, 
                            history[-1]["content"]
                            )
                        }
            ]
        )["message"]["content"]
    )

    history[-1]['content'] = create_prompt_for_t2sql(
        selected_columns, 
        previous_queries, 
        history[-1]["content"]
    )

    stream = ollama.chat(model=MODEL_NAME, messages=history, stream=True)
    for chunk in stream:
        if "message" in chunk and "content" in chunk["message"]:
            yield chunk["message"]["content"]