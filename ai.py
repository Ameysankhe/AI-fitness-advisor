import requests
import uuid
import json
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path="./config/.env")

MACRO_FLOW_AUTH_TOKEN = os.getenv("ASTRA_MACRO_FLOW_AUTH_TOKEN")
AI_FLOW_AUTH_TOKEN = os.getenv("ASTRA_AI_FLOW_AUTH_TOKEN")

GET_MACROS_URL = (
    "https://aws-us-east-2.langflow.datastax.com/lf/"
    "ae9d6373-2c60-49ad-8d94-39300af5309d/api/v1/run/"
    "501b295c-101a-401e-96b7-918ce5e12782"
)

ASK_AI_URL = (
    "https://aws-us-east-2.langflow.datastax.com/lf/"
    "ae9d6373-2c60-49ad-8d94-39300af5309d/api/v1/run/"
    "cb0a924c-aed3-42e9-81db-dee7df927ae2"
)

MACRO_HEADERS = {
    "X-DataStax-Current-Org": "f58cebdd-874c-4aef-af8e-5d431a1b1646",
    "Authorization": f"Bearer {MACRO_FLOW_AUTH_TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

ASK_AI_HEADERS = {
    "X-DataStax-Current-Org": "f58cebdd-874c-4aef-af8e-5d431a1b1646",
    "Authorization": f"Bearer {AI_FLOW_AUTH_TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

def dict_to_string(obj, level=0):
    strings = []
    indent = "  " * level  
    
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(value, (dict, list)):
                nested_string = dict_to_string(value, level + 1)
                strings.append(f"{indent}{key}: {nested_string}")
            else:
                strings.append(f"{indent}{key}: {value}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            nested_string = dict_to_string(item, level + 1)
            strings.append(f"{indent}Item {idx + 1}: {nested_string}")
    else:
        strings.append(f"{indent}{obj}")

    return ", ".join(strings)


def get_macros(profile: str, goals: str):
    """
    Calls the Langflow macro flow and returns macros as a Python dict.
    """

    payload = {
        "output_type": "text",
        "input_type": "text",
        "tweaks": {
            "TextInput-hlJLc": {"input_value": ", ".join(goals)},
            "TextInput-9kHno": {"input_value": dict_to_string(profile)},
        },
        "session_id": str(uuid.uuid4())
    }

    try:
        response = requests.post(GET_MACROS_URL, json=payload, headers=MACRO_HEADERS)
        response.raise_for_status()

        data = response.json()

        result_text = data["outputs"][0]["outputs"][0]["outputs"]["text"]["message"]

        result_dict = json.loads(result_text)

        return result_dict

    except Exception as e:
        print("Error:", e)
        return None
    
def ask_ai(question: str, profile: str):
    """
    Calls the 'Ask AI' Langflow and returns the LLM's final reply as text.
    """

    payload = {
        "output_type": "text",
        "input_type": "text",
        "tweaks": {
            "TextInput-1tGbJ": {   
                "input_value": dict_to_string(profile)
            },
            "TextInput-1DJH8": {   
                "input_value": question
            }
        },
        "session_id": str(uuid.uuid4())
    }

    try:
        response = requests.post(ASK_AI_URL, json=payload, headers=ASK_AI_HEADERS)
        response.raise_for_status()
        data = response.json()

        result_text = data["outputs"][0]["outputs"][0]["outputs"]["text"]["message"]

        return result_text

    except Exception as e:
        print("Error during ask_ai():", e)
        return None
    
if __name__ == "__main__":
    result = get_macros("Muscle gain", "name: Amey, age: 22, weight: 60kg, height: 166cm, activity level: moderate")
    print(result)