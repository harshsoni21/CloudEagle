from django.urls import path
from .views import get_agent_response, chat_page

urlpatterns = [
    path('CloudEagle/APIv1/AskAgent/', get_agent_response, name='ask_agent'),
    path('CloudEagle/ChatPage/', chat_page, name='chat_page'),
]
