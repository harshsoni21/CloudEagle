# CloudEagle - Country Information AI Agent

An intelligent AI agent that answers questions about countries using real-time data from the REST Countries API.

## Features
- **Intelligent Intent Extraction**: Understands what country and fields you are asking about.
- **Real-time Data Fetching**: Retrieves the latest info directly from public sources.
- **Redis Caching & storage**: uses Redis for high-performance caching of API data and persistent storage of chat histories.
- **State-of-the-Art Chat Engine**: powered by a multi-node LangGraph workflow and Ollama/OpenAI for intelligent, context-aware responses.
- **Streaming Responses**: Get answers chunk-by-chunk for a smoother UI experience.
- **Web Search Fallback**: Automatically searches the web if the primary database lacks information.

## Architecture & Tech Stack
- **State-of-the-Art Chat Engine**: Built using **LangGraph** for advanced workflow orchestration, enabling stateful, multi-actor AI agent behavior.
- **Large Language Models**: Powered by **Ollama (Llama 3.1)** or **OpenAI** for high-accuracy intent extraction and answer synthesis.
- **High-Performance Caching**: **Redis** is integrated for both caching external API responses and persisting session-based chat history, ensuring low-latency interactions.
- **Backend Framework**: **Django** provides the robust, production-ready REST API architecture.

## How to See the Answer

### 1. Using the Chat Interface (Recommended)
1. Run the server: `python manage.py runserver`
2. Open your browser and navigate to: `http://127.0.0.1:8000/CloudEagle/ChatPage/`
3. Type your question (e.g., "How many people live in India?") and press Enter.
4. The answer will appear in real-time in the chat window.

### 2. Using the API Directly
You can send a `POST` request to the API endpoint:
- **Endpoint**: `/CloudEagle/APIv1/AskAgent/`
- **Method**: `POST`
- **Payload**: `{"user_id": "your_id", "user_query": "your_question"}`

Example:
```bash
curl -X POST http://127.0.0.1:8000/CloudEagle/APIv1/AskAgent/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "dev_01", "user_query": "What is the currency of Japan?"}'
```

## Setup & Configuration
- Ensure you have a `.env` file with your API keys (e.g., `GOOGLE_API_KEY`).
- Install dependencies: `pip install -r requirements.txt`
- Run migrations: `python manage.py migrate`

For detailed technical specs, see [API_DOCUMENTATION.md](file:///d:/System%20Design/CloudEdge/CloudEagle/API_DOCUMENTATION.md).
