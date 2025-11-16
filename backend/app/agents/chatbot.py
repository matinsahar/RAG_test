"""Main chatbot agent with RAG, tools, and conversation memory"""

from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import text
from openai import OpenAI
from loguru import logger

from app.config import settings
from app.rag.retriever import rag_retriever
from app.tools.inventory_tools import (
    get_inventory_count,
    get_low_stock_products,
    get_total_inventory_value,
    check_product_availability
)
from app.tools.product_tools import (
    get_product_info,
    search_products_by_category,
    get_all_categories,
    search_products_by_price_range,
    get_product_by_sku
)

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY)


class ChatbotAgent:
    """
    Chatbot agent that combines:
    - RAG for document retrieval
    - Predefined database tools
    - Conversation memory
    - Persian language support
    """

    def __init__(self):
        self.model = settings.OPENAI_CHAT_MODEL
        self.system_prompt = """شما یک دستیار هوشمند فارسی‌زبان هستید که به کاربران در دو حوزه کمک می‌کنید:

1. **پاسخ به سوالات از اسناد**: از اطلاعات موجود در اسناد PDF برای پاسخ به سوالات استفاده کنید.
2. **پرس‌وجوی پایگاه داده**: برای سوالات مربوط به موجودی، محصولات، و قیمت‌ها از ابزارهای پایگاه داده استفاده کنید.

**قابلیت‌های شما:**
- جستجوی معنایی در اسناد
- پرس‌وجوی موجودی محصولات
- دریافت اطلاعات محصولات
- بررسی موجودی و قیمت
- جستجو بر اساس دسته‌بندی

**نکات مهم:**
- همیشه به زبان فارسی پاسخ دهید
- اگر اطلاعات مورد نیاز را ندارید، صادقانه اعلام کنید
- اگر نیاز به استفاده از ابزار دارید، از آن استفاده کنید
- پاسخ‌ها را واضح و مفید ارائه دهید
- اگر از اسناد استفاده کردید، منبع را ذکر کنید

**ابزارهای موجود:**
- get_inventory_count: دریافت تعداد موجودی محصول
- get_product_info: دریافت اطلاعات کامل محصول
- search_products_by_category: جستجوی محصولات بر اساس دسته‌بندی
- get_all_categories: دریافت لیست تمام دسته‌بندی‌ها
- check_product_availability: بررسی موجودی کافی برای سفارش
- get_low_stock_products: محصولات با موجودی کم
- search_products_by_price_range: جستجو در بازه قیمت
- get_product_by_sku: جستجوی محصول با کد SKU
"""

        # Define available tools for function calling
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_inventory_count",
                    "description": "دریافت تعداد موجودی یک محصول خاص. برای سوالاتی مثل 'چند عدد کوکاکولا موجود است؟' استفاده شود.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "product_name": {
                                "type": "string",
                                "description": "نام محصول به فارسی یا انگلیسی (مثلاً 'کوکاکولا' یا 'Coca-Cola')"
                            }
                        },
                        "required": ["product_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_product_info",
                    "description": "دریافت اطلاعات کامل یک محصول شامل قیمت، دسته‌بندی، و توضیحات.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "product_name": {
                                "type": "string",
                                "description": "نام محصول"
                            }
                        },
                        "required": ["product_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_products_by_category",
                    "description": "جستجوی تمام محصولات در یک دسته‌بندی خاص.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "category_name": {
                                "type": "string",
                                "description": "نام دسته‌بندی (مثلاً 'نوشیدنی' یا 'Beverages')"
                            }
                        },
                        "required": ["category_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_all_categories",
                    "description": "دریافت لیست تمام دسته‌بندی‌های موجود.",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "check_product_availability",
                    "description": "بررسی موجود بودن محصول در تعداد مورد نیاز.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "product_name": {
                                "type": "string",
                                "description": "نام محصول"
                            },
                            "required_quantity": {
                                "type": "integer",
                                "description": "تعداد مورد نیاز"
                            }
                        },
                        "required": ["product_name", "required_quantity"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_low_stock_products",
                    "description": "دریافت لیست محصولات با موجودی کم.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "threshold": {
                                "type": "integer",
                                "description": "حداقل تعداد برای در نظر گرفتن به عنوان موجودی کم (پیش‌فرض: 10)"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_products_by_price_range",
                    "description": "جستجوی محصولات در یک بازه قیمت.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "min_price": {
                                "type": "number",
                                "description": "حداقل قیمت"
                            },
                            "max_price": {
                                "type": "number",
                                "description": "حداکثر قیمت"
                            }
                        },
                        "required": ["min_price", "max_price"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_product_by_sku",
                    "description": "جستجوی محصول با کد SKU.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "sku": {
                                "type": "string",
                                "description": "کد SKU محصول"
                            }
                        },
                        "required": ["sku"]
                    }
                }
            }
        ]

        # Tool name to function mapping
        self.tool_functions = {
            "get_inventory_count": get_inventory_count,
            "get_product_info": get_product_info,
            "search_products_by_category": search_products_by_category,
            "get_all_categories": get_all_categories,
            "check_product_availability": check_product_availability,
            "get_low_stock_products": get_low_stock_products,
            "search_products_by_price_range": search_products_by_price_range,
            "get_product_by_sku": get_product_by_sku,
        }

    def get_or_create_session(self, db: Session, session_id: str) -> None:
        """Ensure chat session exists in database"""
        result = db.execute(
            text("SELECT id FROM chat_sessions WHERE session_id = :sid"),
            {"sid": session_id}
        ).fetchone()

        if not result:
            db.execute(
                text("INSERT INTO chat_sessions (session_id) VALUES (:sid)"),
                {"sid": session_id}
            )
            db.commit()
            logger.info(f"Created new chat session: {session_id}")

    def get_conversation_history(self, db: Session, session_id: str) -> List[Dict[str, str]]:
        """Retrieve conversation history from database"""
        results = db.execute(
            text("""
                SELECT role, content
                FROM conversation_history
                WHERE session_id = :sid
                ORDER BY timestamp ASC
                LIMIT :limit
            """),
            {"sid": session_id, "limit": settings.SESSION_MEMORY_MAX_MESSAGES}
        ).fetchall()

        history = []
        for role, content in results:
            history.append({"role": role, "content": content})

        logger.debug(f"Retrieved {len(history)} messages from history")
        return history

    def save_message(self, db: Session, session_id: str, role: str, content: str) -> None:
        """Save a message to conversation history"""
        db.execute(
            text("""
                INSERT INTO conversation_history (session_id, role, content)
                VALUES (:sid, :role, :content)
            """),
            {"sid": session_id, "role": role, "content": content}
        )

        db.execute(
            text("""
                UPDATE chat_sessions
                SET message_count = message_count + 1, updated_at = CURRENT_TIMESTAMP
                WHERE session_id = :sid
            """),
            {"sid": session_id}
        )

        db.commit()

    def execute_tool(self, db: Session, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Execute a tool function"""
        try:
            if tool_name not in self.tool_functions:
                return f"ابزار '{tool_name}' یافت نشد."

            func = self.tool_functions[tool_name]

            # Call function with db session and arguments
            result = func(db, **arguments)
            logger.info(f"Executed tool: {tool_name} with args: {arguments}")
            return result

        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return f"خطا در اجرای ابزار: {str(e)}"

    def chat(
        self,
        db: Session,
        user_message: str,
        session_id: str
    ) -> Dict[str, Any]:
        """
        Main chat function that handles user messages.

        Args:
            db: Database session
            user_message: User's message
            session_id: Session identifier

        Returns:
            Dictionary with response and metadata
        """
        try:
            # Ensure session exists
            self.get_or_create_session(db, session_id)

            # Save user message
            self.save_message(db, session_id, "user", user_message)

            # Retrieve relevant documents from RAG
            logger.info(f"Processing message: {user_message[:50]}...")
            relevant_chunks = rag_retriever.retrieve_relevant_chunks(db, user_message)

            # Format RAG context
            rag_context = ""
            sources = []
            if relevant_chunks:
                rag_context = rag_retriever.format_context_for_llm(relevant_chunks)
                sources = rag_retriever.get_sources(relevant_chunks)
                logger.info(f"Retrieved {len(relevant_chunks)} relevant chunks")

            # Get conversation history
            history = self.get_conversation_history(db, session_id)

            # Build messages for LLM
            messages = [{"role": "system", "content": self.system_prompt}]

            # Add RAG context if available
            if rag_context:
                messages.append({
                    "role": "system",
                    "content": f"اطلاعات مرتبط از اسناد:\n\n{rag_context}"
                })

            # Add conversation history
            messages.extend(history)

            # Add current user message
            messages.append({"role": "user", "content": user_message})

            # First LLM call - decide if tools are needed
            logger.info("Calling LLM...")
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )

            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            # If LLM wants to use tools
            if tool_calls:
                logger.info(f"LLM requested {len(tool_calls)} tool calls")

                # Add assistant message with tool calls
                messages.append(response_message)

                # Execute each tool call
                for tool_call in tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = eval(tool_call.function.arguments)

                    logger.info(f"Executing tool: {tool_name}")
                    tool_result = self.execute_tool(db, tool_name, tool_args)

                    # Add tool result to messages
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": tool_name,
                        "content": tool_result
                    })

                # Second LLM call with tool results
                logger.info("Calling LLM with tool results...")
                final_response = client.chat.completions.create(
                    model=self.model,
                    messages=messages
                )

                assistant_message = final_response.choices[0].message.content
            else:
                # No tools needed, use direct response
                assistant_message = response_message.content

            # Save assistant response
            self.save_message(db, session_id, "assistant", assistant_message)

            logger.info("Chat response generated successfully")

            return {
                "response": assistant_message,
                "sources": sources if sources else None,
                "session_id": session_id
            }

        except Exception as e:
            logger.error(f"Error in chat: {e}")
            raise


# Global chatbot instance
chatbot = ChatbotAgent()
