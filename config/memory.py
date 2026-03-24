"""
Memory configuration file. This file is used to configure the memory settings for the aplication.
"""

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

# short term memory configuration
checkpointer = InMemorySaver()

# long term memory configuration
store = InMemoryStore()

