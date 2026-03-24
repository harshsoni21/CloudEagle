# CloudEagle API Documentation

This document provides technical details for the CloudEagle Country Information API.

## Endpoints

### 1. Ask Agent (Streaming)
**URL**: `/CloudEagle/APIv1/AskAgent/`  
**Method**: `POST`  
**Content-Type**: `application/json`

**Request Body**:
```json
{
  "user_id": "string",
  "user_query": "string"
}
```
- `user_id`: A unique identifier for the user (e.g., `dev_user_001`).
- `user_query`: The natural language question about a country.

**Response**:
- **Type**: `text/plain` (Streaming)
- **Status**: `200 OK`
- **Behavior**: The response is streamed as raw text chunks. Each chunk contains part of the synthesized answer or an error message.

**Error Responses**:
- `400 Bad Request`: If the JSON is invalid or fails schema validation.
- `405 Method Not Allowed`: If anything other than `POST` is used.

---

### 2. Chat UI Page
**URL**: `/CloudEagle/ChatPage/`  
**Method**: `GET`

**Description**: Renders a dedicated web-based chat interface for interacting with the Country Agent.

---

## Example Usage (cURL)

```bash
curl -X POST http://127.0.0.1:8000/CloudEagle/APIv1/AskAgent/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "tester_01", "user_query": "What is the capital of France?"}'
```

## Security
- Currently uses `@csrf_exempt` for development ease. In production, ensure proper authentication (e.g., JWT) is implemented.
