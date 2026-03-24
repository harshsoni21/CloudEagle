import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.graph import StateGraph, END

from CountryAgent.src.agentCmn import AgentState, IntentExtraction
from CountryAgent.src.promptStore import PromptStore
from CountryAgent.src.redisStore import redis_store
from CountryAgent.src.externalApiController import ExternalApiController

load_dotenv()

# Initialize LLM with Ollama
ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
model_name = os.getenv("OLLAMA_MODEL", "llama3.1")
llm = ChatOllama(model=model_name, base_url=ollama_url, temperature=0)
search_tool = DuckDuckGoSearchRun()

def extract_intent(state: AgentState):
    question = state.get("question")
    user_id = state.get("user_id")
    
    cache_key = f"intent:{user_id}:{question}"
    cached_intent = redis_store.get_cache(cache_key)
    if cached_intent:
        if cached_intent.get("error"):
            return {"error": cached_intent["error"]}
        return cached_intent

    structured_llm = llm.with_structured_output(IntentExtraction)
    prompt = PromptStore.INTENT_EXTRACTION_PROMPT.format(user_id=user_id, question=question)
    
    try:
        result = structured_llm.invoke(prompt)
        
        if not result.is_country_related or not result.country:
            res = {"error": "The question does not appear to be about a specific country."}
            redis_store.set_cache(cache_key, res)
            return res
            
        parsed_res = {
            "country": result.country,
            "fields_of_interest": result.fields_of_interest
        }
        redis_store.set_cache(cache_key, parsed_res)
        return parsed_res
    except Exception as e:
        return {"error": f"Failed to extract intent: {str(e)}"}

def fetch_country_data(state: AgentState):
    country = state.get("country")
    if not country:
        return {"error": "No country identified."}
        
    cache_key = f"country_api:{country.lower()}"
    cached_data = redis_store.get_cache(cache_key)
    if cached_data:
        return {"api_data": cached_data}

    # Fetch from API Client
    result = ExternalApiController.get_country_data(country)
    
    if result.get("api_data"):
        redis_store.set_cache(cache_key, result["api_data"])
        
    return result

def synthesize_answer(state: AgentState):
    question = state["question"]
    api_data = state.get("api_data", {})
    fields = state.get("fields_of_interest", [])
    
    prompt = PromptStore.SYNTHESIZE_ANSWER_PROMPT.format(
        question=question,
        fields=', '.join(fields) if fields else "All details",
        api_data=api_data
    )
    
    try:
        response = llm.invoke(prompt)
        return {"answer": response.content}
    except Exception as e:
        return {"error": f"Failed to synthesize answer: {str(e)}"}

def check_hallucination(state: AgentState):
    question = state["question"]
    synthesized_answer = state.get("answer", "")
    
    prompt = PromptStore.HALLUCINATION_CHECK_PROMPT.format(
        question=question,
        answer=synthesized_answer
    )
    
    try:
        response = llm.invoke(prompt)
        result = response.content.strip().lower()
        if "yes" in result:
            return {"is_hallucinated": True}
        return {"is_hallucinated": False}
    except Exception as e:
        # On error evaluating hallucination, assume false to prevent loop
        return {"is_hallucinated": False}

def web_search_fallback(state: AgentState):
    question = state["question"]
    country = state.get("country", "")
    search_query = f"{country} {question}" if country else question
    
    try:
        # Search DuckDuckGo
        search_results = search_tool.invoke(search_query)
        
        # Synthesize from web data
        prompt = PromptStore.WEB_SEARCH_SYNTHESIZE_PROMPT.format(
            question=question,
            web_context=search_results
        )
        response = llm.invoke(prompt)
        return {"answer": response.content, "web_context": search_results}
    except Exception as e:
        return {"error": f"Web search fallback failed: {str(e)}"}

def handle_error(state: AgentState):
    error = state.get("error", "An unknown error occurred.")
    question = state.get("question", "")
    
    # Handle specifically requested direct rejection
    if error == "The question does not appear to be about a specific country.":
        return {"answer": "This query is not related to our country information service. Please ask about a specific country (e.g., 'What is the population of France?')."}

    prompt = PromptStore.ERROR_HANDLING_PROMPT.format(
        question=question,
        error=error
    )
    try:
        response = llm.invoke(prompt)
        return {"answer": response.content}
    except Exception:
        return {"answer": "I apologize, but I couldn't process your request about that country at the moment."}

def route_after_intent(state: AgentState):
    if state.get("error"):
        return "handle_error"
    return "fetch_country_data"

def route_after_fetch(state: AgentState):
    if state.get("error"):
        # If the API simply failed to find the country (404), maybe web search can help?
        # A true 404 from API will set 'error'. Let's route fetch errors directly to web search!
        return "web_search_fallback"
    return "synthesize_answer"

def route_after_hallucination(state: AgentState):
    if state.get("is_hallucinated"):
        return "web_search_fallback"
    return END

def route_after_search(state: AgentState):
    if state.get("error"):
        return "handle_error"
    return END

# ----- GRAPH COMPILATION -----
workflow = StateGraph(AgentState)
workflow.add_node("extract_intent", extract_intent)
workflow.add_node("fetch_country_data", fetch_country_data)
workflow.add_node("synthesize_answer", synthesize_answer)
workflow.add_node("check_hallucination", check_hallucination)
workflow.add_node("web_search_fallback", web_search_fallback)
workflow.add_node("handle_error", handle_error)

# Edges layout
workflow.set_entry_point("extract_intent")
workflow.add_conditional_edges("extract_intent", route_after_intent)
workflow.add_conditional_edges("fetch_country_data", route_after_fetch)

workflow.add_edge("synthesize_answer", "check_hallucination")
workflow.add_conditional_edges("check_hallucination", route_after_hallucination)

workflow.add_conditional_edges("web_search_fallback", route_after_search)
workflow.add_edge("handle_error", END)

# Final exported Runnable Agent
AgentController = workflow.compile()
