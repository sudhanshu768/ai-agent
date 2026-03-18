import os
import requests
from dotenv import load_dotenv
from ddgs import DDGS

# ---------------- ENV ---------------- #

load_dotenv()
print("API KEY:", os.getenv("OPENROUTER_API_KEY"))

# ---------------- LLM ---------------- #

def llm(prompt):
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "openrouter/auto",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 150
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=15)

        if not response.text:
            return "Error: Empty response"

        result = response.json()
        print("DEBUG:", result)

        if "error" in result:
            return f"API Error: {result['error']['message']}"

        return result["choices"][0]["message"]["content"]

    except Exception as e:
        return f"Error: {str(e)}"

# ---------------- TOOLS ---------------- #

def calculator(expression):
    try:
        return str(eval(expression))
    except:
        return "Error in calculation"

def search(query):
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=3):
                results.append(f"{r['title']}: {r['body']}")
    except Exception as e:
        return f"Search Error: {str(e)}"

    return "\n".join(results)

# ---------------- AGENT ---------------- #

def is_math(query):
    return any(op in query for op in ["+", "-", "*", "/"])

def is_search(query):
    keywords = ["news", "latest", "weather", "today", "temperature", "pune"]
    return any(word in query.lower() for word in keywords)

def agent(query):
    print(f"\nUser: {query}")

    # Calculator
    if is_math(query):
        print("→ Using Calculator")
        return calculator(query)

    # Search
    elif is_search(query):
        print("→ Using Search")
        data = search(query)

        prompt = f"""
You are a helpful assistant.

Answer ONLY based on relevant information.
Ignore unrelated topics.

Question: {query}

Data:
{data}

Give a short and accurate answer (2-3 lines).
"""
        return llm(prompt)

    # LLM
    else:
        print("→ Using LLM")
        return llm(query)

# ---------------- RUN ---------------- #

if __name__ == "__main__":
    while True:
        q = input("\nAsk something: ")
        if q.lower() == "exit":
            break
        print("Answer:", agent(q))