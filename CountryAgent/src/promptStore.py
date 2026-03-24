class PromptStore:
    """
    Central repository for all AI prompts used in LangGraph nodes.
    """
    
    INTENT_EXTRACTION_PROMPT = """Analyze the following question from user {user_id}.
Your task is to determine if the question is strictly about information regarding a specific country (e.g., its population, capital, geography, demographics, etc.) that can be found in a world country informational database.

Rules:
1. If the question is about a specific country's metadata, set `is_country_related` to True and extract the `country` name and `fields_of_interest`.
2. If the question is NOT about a country (e.g., general knowledge, internal institutions, companies, recipes, sports, or programming), set `is_country_related` to False.
3. If the question mentions a country but is primarily about an organization, individual, or specific internal institution (e.g., "What is the RBI in India?"), set `is_country_related` to False.

Examples:
- "What is the capital of Germany?" -> {{is_country_related: true, country: "Germany", fields_of_interest: ["capital"]}}
- "How many people live in Brazil?" -> {{is_country_related: true, country: "Brazil", fields_of_interest: ["population"]}}
- "What is the RBI?" -> {{is_country_related: false, country: null, fields_of_interest: []}}
- "What is the RBI in India?" -> {{is_country_related: false, country: "India", fields_of_interest: []}}
- "How to bake a cake?" -> {{is_country_related: false, country: null, fields_of_interest: []}}
- "Who is the Prime Minister of UK?" -> {{is_country_related: true, country: "United Kingdom", fields_of_interest: ["government"]}}

Question: {question}"""
    
    SYNTHESIZE_ANSWER_PROMPT = """
You are a helpful AI answering questions about countries. 
User Question: "{question}"
Fields of Interest: {fields}
Country Information: {api_data}

Provide a clear, accurate, and concise answer to the user's question based strictly on the provided Country Information.
Do NOT mention "API", "database", "source", or "according to the data" in your final answer. Just provide the information naturally.
If the information doesn't contain the answer to the specific question, state that the information is not available for this country.
"""

    ERROR_HANDLING_PROMPT = """
The user asked: "{question}"
However, our system encountered the following issue: "{error}"

IMPORTANT: If the error is "The question does not appear to be about a specific country.", you MUST respond exactly with:
"This query is not related to our country information service. Please ask about a specific country (e.g., 'What is the population of France?')."

Do NOT provide any other explanation or brainstorming for out-of-context questions.
For any other types of errors, generate a polite, helpful, and concise response explaining the issue without leaking system details.
"""

    HALLUCINATION_CHECK_PROMPT = """
You are a strict Hallucination Checker.
User Question: "{question}"
Synthesized Answer: "{answer}"

Did the synthesized answer explicitly state that the data is not available, or fail to actually answer the specific question requested? 
If the answer says something like "The data is not available" or admits it doesn't know, it is considered a hallucination/missing data.
Respond with exactly "yes" if the answer is missing the data/hallucinating, or exactly "no" if the answer successfully addresses the user's question.
"""

    WEB_SEARCH_SYNTHESIZE_PROMPT = """
You are a helpful AI answering questions about countries.
User Question: "{question}"
Context: {web_context}

Provide a clear, accurate, and concise answer to the user's question based ONLY on the provided Context. 
Do NOT mention "web search", "online", "database", or "search results" in your final answer. Just provide the information naturally.
If the context doesn't contain the answer, politely state that the information is not currently available.
"""
