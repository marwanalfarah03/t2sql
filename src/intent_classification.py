import json
import ollama
from src.users_and_chats_utils import MODEL_NAME, INTENT_CLASSIFICATION_MODEL_PROMPT, get_previous_queries
from src.create_prompts import create_prompt_for_intent_classification
import re

with open(INTENT_CLASSIFICATION_MODEL_PROMPT, 'r', encoding="utf-8") as f:
    intent_classification_system_prompt = f.read()

def intent_classification(user_input, history):

    stream = ollama.chat(model=MODEL_NAME, 
                         stream=True,
                         messages=[{"role": "system", "content": intent_classification_system_prompt}, 
                                   {"role": "user", "content": create_prompt_for_intent_classification(
                                       get_previous_queries(history), 
                                       user_input)}])
    
    for chunk in stream:
        if "message" in chunk and "content" in chunk["message"]:
            yield chunk["message"]["content"]