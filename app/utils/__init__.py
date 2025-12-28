from functools import lru_cache
from langchain_core.prompts import ChatPromptTemplate,MessagesPlaceholder
from app.helpers.prompt import system_prompt
# Cache embeddings to avoid reloading
# Cache prompt template
@lru_cache(maxsize=1)
def get_prompt_template():
    """Cached prompt template"""
    return ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    # ("system", "first_turn={first_turn}"),
    # MessagesPlaceholder("context"),
    # MessagesPlaceholder("history"),
    ("human", "{input}")
])