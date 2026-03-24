import os
import json
import jsonschema
from django.conf import settings
from django.shortcuts import render
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from CountryAgent.src.agentController import AgentController
from CloudEagle.AppLogging import app_logger

def _get_schema_info():
    """
    Dynamically load and return the JSON validation schema from the config directory.
    """
    schema_path = os.path.join(settings.BASE_DIR, 'config', 'appSchema.json')
    try:
        with open(schema_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        app_logger.warning(f"Could not load JSON validation schema from {schema_path}: {e}")
        return None

@require_GET
def chat_page(request):
    """
    Renders the Chat UI template.
    Route: /CloudEagle/ChatPage/
    """
    return render(request, 'chat_page.html')

def _validate_request(req_info):
    """
    Internal function to validate the incoming dictionary payload against the loaded JSON Schema.
    Returns a tuple of (bool: is_valid, str: error_message).
    """
    schema = _get_schema_info()
    if schema:
        try:
            jsonschema.validate(instance=req_info, schema=schema)
            return True, ""
        except jsonschema.exceptions.ValidationError as e:
            return False, e.message
            
    # Fallback validation if schema couldn't be loaded
    if not req_info.get("user_id") or not req_info.get("user_query"):
        return False, "Both 'user_id' and 'user_query' are required."
    return True, ""

def generate_agent_stream(user_query, user_id):
    """
    Generator that dynamically streams the final response string directly.
    """
    app_logger.info(f"Starting LangGraph stream for User: {user_id}")
    try:
        # LangGraph .stream() yields intermediate state outputs block-by-block
        for chunk in AgentController.stream({"question": user_query, "user_id": user_id}):
            for node_name, node_state in chunk.items():
                if "answer" in node_state:
                    if node_name in ["synthesize_answer", "web_search_fallback", "handle_error"]:
                        app_logger.info(f"Yielding answer from {node_name} to client")
                        yield str(node_state['answer'])
                        break
                elif "error" in node_state:
                    app_logger.error(f"Execution error mapped in {node_name}: {node_state['error']}")
                    yield f"Error: {node_state['error']}"
                    break
    except Exception as e:
        error_msg = str(e)
        app_logger.error(f"Agent generator crashed: {error_msg}")
        if "key" in error_msg.lower() and "google" in error_msg.lower():
             yield "Error: LLM API key configuration error. Please ensure GOOGLE_API_KEY is properly set in the environment."
        else:
             yield f"Stream crashed: {str(e)}"

@csrf_exempt
@require_POST
def get_agent_response(request):
    """
    External API View that processes 'AskAgent' requests using normal Django.
    Validates input using _validate_request and passes execution to a StreamingHttpResponse generator.
    """
    app_logger.info("Incoming POST request to /CloudEagle/APIv1/AskAgent/")
    try:
        req_info = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        app_logger.error("JSONDecodeError on incoming request.")
        return JsonResponse({"error": "Invalid JSON payload format."}, status=400)

    # 1. Validate request body
    is_valid, error_msg = _validate_request(req_info)
    if not is_valid:
        app_logger.warning(f"Request validation failed: {error_msg}")
        return JsonResponse({
            "error": "Schema Validation Error",
            "details": error_msg
        }, status=400)
    
    # 2. Extract validated payload
    user_id = req_info.get("user_id")
    user_query = req_info.get("user_query")
    
    app_logger.info(f"Request validated successfully for {user_id}. Proceeding to graph.")
    
    # 3. Return Streaming Response containing yielding node metrics
    response = StreamingHttpResponse(
        generate_agent_stream(user_query, user_id),
        content_type='text/plain'
    )
    # Important: prevent browser buffering so updates show instantly
    response['Cache-Control'] = 'no-cache'
    response['X-Accel-Buffering'] = 'no'
    return response
