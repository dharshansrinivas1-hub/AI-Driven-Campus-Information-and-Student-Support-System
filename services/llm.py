import logging
import google.generativeai as genai
from config import Config

logger = logging.getLogger(__name__)

# Initialize Google Gemini configuration if key is available
GEMINI_AVAILABLE = False
if Config.GEMINI_API_KEY:
    try:
        genai.configure(api_key=Config.GEMINI_API_KEY)
        GEMINI_AVAILABLE = True
        logger.info("Google Gemini API successfully configured.")
    except Exception as e:
        logger.error(f"Failed to configure Google Gemini API: {e}")
        GEMINI_AVAILABLE = False
else:
    logger.warning("GEMINI_API_KEY is not set. The chatbot will run in Local Fallback Retrieval Mode.")

def generate_llm_response(query, context_chunks, faq_match=None):
    """
    Generates a response for the user query using Google Gemini.
    If Gemini is unavailable, formats the retrieved context directly for the user.
    """
    # 1. Compile context string from retrieved chunks
    context_str = ""
    sources = []
    
    if context_chunks:
        for idx, chunk in enumerate(context_chunks):
            doc_title = chunk['metadata'].get('title', 'Document')
            doc_category = chunk['metadata'].get('category', 'General')
            context_str += f"\n[Source: {doc_title} ({doc_category})]\n{chunk['document']}\n"
            
            source_info = f"{doc_title} ({doc_category})"
            if source_info not in sources:
                sources.append(source_info)

    # 2. Add FAQ match if present
    faq_str = ""
    if faq_match:
        faq_str = f"FAQ Question: {faq_match['question']}\nFAQ Answer: {faq_match['answer']}\n"

    # 3. If Gemini is available, query it
    if GEMINI_AVAILABLE:
        try:
            # Setting up system instructions for professional academic behavior
            system_instruction = (
                "You are an AI Campus Information Assistant for our college. "
                "Answer the student's question accurately using the provided Context and FAQ references. "
                "Ensure your tone is polite, professional, and helpful. "
                "If the context does not contain enough information to answer the question, state that you "
                "don't have the official record for that detail but suggest who they might contact, or answer using "
                "general university protocols while clearly marking it as such. "
                "Structure your responses nicely with bullet points and bold headers where appropriate."
            )
            
            prompt = f"""
System Instructions: {system_instruction}

College Knowledge Base Context:
{context_str}

Direct FAQ Match:
{faq_str}

Student Question: {query}

Provide a comprehensive, accurate response based on the above information. At the end, list the sources used if any.
"""
            
            # Using the stable gemini-1.5-flash model
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content(prompt)
            
            if response and response.text:
                return response.text.strip()
                
        except Exception as e:
            logger.error(f"Error calling Google Gemini API: {e}. Falling back to local output.")

    # 4. Local Fallback Retrieval Mode: Build structured text response manually
    return compile_local_fallback_response(query, context_str, faq_match, sources)


def compile_local_fallback_response(query, context_str, faq_match, sources):
    """Formats a beautiful, structured answer directly from matching context and FAQs."""
    response_text = ""
    
    if faq_match:
        response_text += f"### FAQ Direct Match\n"
        response_text += f"**Question:** {faq_match['question']}\n"
        response_text += f"**Answer:** {faq_match['answer']}\n\n"
        
    if context_str:
        response_text += f"### Retrieved Campus Information\n"
        response_text += f"Here is the relevant information extracted from our official documents:\n"
        response_text += f"_{context_str.strip()}_\n\n"
        
    if not response_text:
        response_text += (
            "### Response\n"
            "I'm sorry, I couldn't find any direct matches in our FAQs or uploaded campus documents for your query. "
            "Please try rephrasing your question or check the college notices board for recent updates."
        )
    else:
        if sources:
            response_text += f"**Sources Referenced:** {', '.join(sources)}"
            
    return response_text
