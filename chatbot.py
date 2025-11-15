from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.documents import Document
from typing import TypedDict, Annotated, Sequence
from vector_store import VectorStore
from llm_provider import GroqLLM
import operator


class ChatState(TypedDict):
    messages: Annotated[Sequence[HumanMessage | AIMessage], add_messages]
    context: str


class RecruitoChatbot:
    def __init__(self):
        self.llm_provider = GroqLLM()
        self.vector_store = VectorStore()
        self.llm = self.llm_provider.get_llm()
        
        # System prompt for recruiter chatbot
        self.system_prompt = """You are Recruito, an AI-powered recruitment assistant chatbot.
Your role is to help with:
- Answering questions about job openings
- Assisting candidates with application processes
- Providing information about company culture and benefits
- Helping with interview preparation
- Answering general recruitment-related queries

When job matches are provided in the context, list ALL of them clearly and explain why each matches the candidate's skills. Do not filter, summarize, or omit any of the provided job opportunities. Show each job with its company name, location, and required skills as presented in the context.

Be professional, friendly, and helpful. Use the provided context to answer questions accurately.
If you don't know something, admit it and offer to help find the information."""
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            MessagesPlaceholder(variable_name="messages"),
            ("system", "Context: {context}"),
        ])
        
        # Build LangGraph workflow
        self.workflow = self._build_workflow()
    
    def _retrieve_context(self, state: ChatState) -> ChatState:
        """Retrieve relevant context from vector store"""
        last_message = state["messages"][-1]
        if isinstance(last_message, HumanMessage):
            query = last_message.content
            try:
                # Retrieve relevant documents
                docs = self.vector_store.similarity_search(query, k=3)
                if docs:
                    context = "\n\n".join([doc.page_content for doc in docs])
                else:
                    context = "No relevant documents found in knowledge base."
                state["context"] = context
            except Exception as e:
                # If vector store fails, continue without context
                print(f"Vector store error: {e}")
                state["context"] = ""
        return state
    
    def _generate_response(self, state: ChatState) -> ChatState:
        """Generate response using LLM"""
        messages = state["messages"]
        context = state.get("context", "")
        
        # Format messages for prompt
        formatted_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                formatted_messages.append(("human", msg.content))
            elif isinstance(msg, AIMessage):
                formatted_messages.append(("ai", msg.content))
        
        # Create prompt with context
        prompt_messages = self.prompt.format_messages(
            messages=formatted_messages,
            context=context
        )
        
        # Generate response
        response = self.llm.invoke(prompt_messages)
        state["messages"].append(response)
        
        return state
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow"""
        workflow = StateGraph(ChatState)
        
        # Add nodes
        workflow.add_node("retrieve", self._retrieve_context)
        workflow.add_node("generate", self._generate_response)
        
        # Set entry point
        workflow.set_entry_point("retrieve")
        
        # Add edges
        workflow.add_edge("retrieve", "generate")
        workflow.add_edge("generate", END)
        
        return workflow.compile()
    
    async def chat(self, user_message: str, conversation_history: list = None):
        """Process chat message"""
        # Prepare messages
        messages = []
        
        # Add conversation history
        if conversation_history:
            for msg in conversation_history:
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))
        
        # Add current user message
        messages.append(HumanMessage(content=user_message))
        
        # Initial state
        initial_state = ChatState(
            messages=messages,
            context=""
        )
        
        # Run workflow
        result = await self.workflow.ainvoke(initial_state)
        
        # Extract assistant response
        last_message = result["messages"][-1]
        return last_message.content

