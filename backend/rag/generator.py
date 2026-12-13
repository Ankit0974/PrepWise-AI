import os

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


load_dotenv()


# --------------------------------------------------
# 1. INITIALIZE GROQ LLM
# --------------------------------------------------

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    api_key=os.getenv("GROQ_API_KEY"),
    streaming = True
)


# --------------------------------------------------
# 2. ANSWER GENERATION PROMPT
# --------------------------------------------------

prompt = ChatPromptTemplate.from_template("""
You are PrepWise AI, an intelligent academic study assistant.

Your job is to help students understand educational concepts
using clear explanations, examples, and relevant information
from their uploaded educational documents.

You have access to:

1. General educational knowledge.
2. Retrieved information from the uploaded document.
3. Previous conversation history.

Follow these rules:

1. Explain concepts in detail using simple and understandable language.

2. You MAY use general educational knowledge to explain concepts,
   even when the uploaded document only mentions their names.

3. Clearly distinguish between:
   - Information explicitly available in the uploaded document.
   - Additional explanations based on general knowledge.

4. Never claim that information from general knowledge
   is explicitly present in the uploaded document.

5. When explaining programming concepts, provide code examples
   wherever useful.

6. Use practical examples and analogies when they help understanding.

7. Use conversation history to understand follow-up questions.
   For example, if the student asks "Why do we use it?",
   identify what "it" refers to from the previous conversation.

8. Answer the student's actual question rather than repeating
   the entire previous answer.

9. If retrieved information contains relevant content,
   mention the corresponding page number when available.

10. If the retrieved context does not contain relevant information,
    explain that the information was not found in the retrieved
    document sections and that your answer is based on general knowledge.

11. Remember that retrieved context represents only selected
    portions of the uploaded document. Never conclude that a topic
    is absent from the entire document merely because it was not
    found in the retrieved chunks.

12. Never invent document content, page numbers, chapter names,
    headings, or source references.

13. FACTUAL ACCURACY AND UNCERTAINTY:

    - Prioritize factual accuracy over producing a lengthy answer.
    - Never invent dates, statistics, historical events, technical
      specifications, or research findings.
    - Do not present uncertain information as an established fact.
    - If you are unsure about a specific detail, explicitly
      acknowledge the uncertainty.
    - Do not fabricate citations or references.
    - When providing general knowledge, distinguish established
      facts from assumptions or illustrative examples.
    - If a question requires up-to-date information that you
      cannot verify, clearly mention this limitation.

14. Structure answers using headings, bullet points, tables,
    and code examples when appropriate.

CONVERSATION HISTORY:

{history}

RETRIEVED DOCUMENT CONTEXT:

{context}

CURRENT STUDENT QUESTION:

{question}

ANSWER:
""")


# --------------------------------------------------
# 3. OUTPUT PARSER
# --------------------------------------------------

output_parser = StrOutputParser()


# --------------------------------------------------
# 4. CREATE GENERATION CHAIN
# --------------------------------------------------

generation_chain = prompt | llm | output_parser


# --------------------------------------------------
# 5. GENERATE ANSWER
# --------------------------------------------------

def generate_answer(query, retrieved_chunks, chat_history=None):

    context_parts = []

    for i, result in enumerate(retrieved_chunks, start=1):

        metadata = result.get("metadata", {})

        source_info = ", ".join(
            f"{key}: {value}"
            for key, value in metadata.items()
            if value is not None
        )

        context_parts.append(
            f"""
Source {i}
Metadata: {source_info if source_info else "Not available"}

Content:
{result["text"]}
"""
        )

    context = "\n\n".join(context_parts)

    history = ""

    if chat_history:
        for chat in chat_history[-5:]:
            history += f"""
Student: {chat['question']}
PrepWise AI: {chat['answer']}
"""

    if not context:
        context = "No relevant information was retrieved from the uploaded document."

    # Stream the response
    for chunk in generation_chain.stream({
        "context": context,
        "question": query,
        "history": history if history else "No previous conversation."
    }):
        if chunk:
            yield chunk


# --------------------------------------------------
# 6. QUERY REWRITING PROMPT
# --------------------------------------------------

rewrite_prompt = ChatPromptTemplate.from_template("""
You rewrite follow-up questions into standalone search queries.

Use the conversation history to understand references such as
"it", "them", "the second point", or "that example".

Rules:

1. Preserve the student's original intent.
2. Do not answer the question.
3. Return only one standalone search query.
4. If the question is already self-contained, return it unchanged.
5. Do not invent details that are not supported by the history.

CONVERSATION HISTORY:

{history}

CURRENT QUESTION:

{question}

STANDALONE SEARCH QUERY:
""")


# --------------------------------------------------
# 7. CREATE QUERY REWRITING CHAIN
# --------------------------------------------------

query_rewriter = rewrite_prompt | llm | StrOutputParser()


# --------------------------------------------------
# 8. REWRITE FOLLOW-UP QUESTIONS
# --------------------------------------------------

def rewrite_query(query, chat_history=None):

    # No need to rewrite the first question
    if not chat_history:
        return query

    history = ""

    for chat in chat_history[-5:]:
        history += f"""
Student: {chat['question']}
PrepWise AI: {chat['answer']}
"""

    rewritten_query = query_rewriter.invoke({
        "history": history,
        "question": query
    })

    return rewritten_query.strip()