import re
from typing import List, Dict, Any, Optional
from app.services.ai.providers.base import AIProvider
from app.core.logging import logger

class MockAIProvider(AIProvider):
    """
    Intelligent local AI provider that operates without external API keys.
    Extracts answers strictly from grounded RAG context, enforces owner discount
    policies, prevents hallucinations, and supports English, Hindi, and Hinglish.
    """
    async def generate_response(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.2,
        max_tokens: int = 500
    ) -> str:
        prompt_lower = system_prompt.lower()
        msg_lower = user_message.lower().strip()

        # Detect language cues
        is_hindi = bool(re.search(r'[\u0900-\u097F]', user_message))
        is_hinglish = any(w in msg_lower for w in ["kya", "hai", "kitna", "batao", "kaise", "kab", "fees", "chahiye", "mil sakta", "sir", "bhaiya", "hoga", "hain", "karna", "krna", "nahi", "bataiye", "shukriya", "acha"])

        # 1. Check Human Handoff triggers in message
        if any(w in msg_lower for w in ["talk to someone", "human", "agent", "executive", "representative", "manager", "connect me", "kisi se baat", "call me", "speak to", "real person", "support team"]):
            if is_hindi:
                return "ज़रूर, मैं आपकी बात अपनी टीम से करवाता हूँ। क्या आप संक्षेप में बता सकते हैं कि आपको किस विषय में सहायता चाहिए?"
            elif is_hinglish:
                return "Sure! Main aapki baat humari team se connect kar deta hoon. Aap please batayein aapko kis baare mein help chahiye?"
            return "Sure. I'll connect you with our team right away. Could you briefly let me know what you'd like assistance with?"

        # 2. Check Discount Request
        if any(w in msg_lower for w in ["discount", "offer", "kam karo", "discount milega", "kam hoga", "coupon", "deal"]):
            # Check max discount from prompt
            max_disc_match = re.search(r'max discount[:\s]+(\d+)%?', prompt_lower)
            max_disc = max_disc_match.group(1) if max_disc_match else "10"
            if is_hindi:
                return f"हम नए ग्राहकों को अधिकतम {max_disc}% तक की छूट प्रदान कर सकते हैं। अधिक जानकारी के लिए टीम से संपर्क करें।"
            elif is_hinglish:
                return f"Hum new members ke liye maximum {max_disc}% tak ka discount offer karte hain. Kya aap detail janna chahte hain?"
            return f"We can offer a maximum discount of up to {max_disc}% for eligible new registrations. Would you like to proceed with that?"

        # 3. Check Appointment / Visit Enquiry (Explicit booking or visit requests)
        if any(w in msg_lower for w in ["visit tomorrow", "visit today", "schedule visit", "book slot", "book appointment", "trial workout", "demo class", "site visit", "trial session", "table booking", "table for"]):
            if is_hindi:
                return "ज़रूर! मैंने आपके विज़िट का अनुरोध टीम को भेज दिया है। हमारी टीम जल्द ही आपसे समय की पुष्टि करेगी।"
            elif is_hinglish:
                return "Sure! Maine aapka visit request team ko forward kar diya hai. Humari team jald hi confirm karegi."
            return "Sure. I'll send your visit request to the team for confirmation. Our team will get back to you shortly."

        # 4. Extract answers from Grounded Context in system_prompt
        # Context is passed in section [APPROVED BUSINESS KNOWLEDGE]
        knowledge_match = re.search(r'\[approved business knowledge\]\s*(.*?)(?=\n\[|\Z)', system_prompt, re.DOTALL | re.IGNORECASE)
        knowledge_text = knowledge_match.group(1).strip() if knowledge_match else ""

        if knowledge_text and len(knowledge_text) > 10:
            lines = [l.strip() for l in knowledge_text.splitlines() if l.strip()]

            # Score each knowledge line by matching words with user query
            stop_words = {"provide", "offer", "have", "give", "tell", "want", "need", "please", "know", "like", "what", "where", "when", "how", "your", "ours", "this", "that", "there", "here", "with", "from", "about"}
            msg_words = [w for w in re.findall(r'[\w\u0900-\u097F]+', msg_lower) if len(w) > 2 and w not in stop_words]
            
            best_line = None
            best_match_count = 0
            
            for line in lines:
                l_lower = line.lower()
                matches = sum(1 for w in msg_words if w in l_lower)
                
                # Check for specific semantic topics
                if "steam" in msg_lower and "steam" in l_lower:
                    matches += 5
                if ("hour" in msg_lower or "timing" in msg_lower or "open" in msg_lower or "समय" in user_message or "khul" in msg_lower) and any(k in l_lower for k in ["timing", "hour", "open", "am", "pm"]):
                    matches += 3
                if ("fee" in msg_lower or "price" in msg_lower or "cost" in msg_lower or "kitna" in msg_lower or "fees" in msg_lower) and any(k in l_lower for k in ["₹", "rs", "fee", "price", "month", "package"]):
                    matches += 3
                if ("neet" in msg_lower or "jee" in msg_lower or "upsc" in msg_lower or "course" in msg_lower) and any(k in l_lower for k in ["neet", "jee", "upsc", "course"]):
                    matches += 3

                if matches > best_match_count:
                    best_match_count = matches
                    best_line = line

            if best_line and best_match_count >= 2:
                # Clean prefix like "FAQ Q: ... A: ..." or "- [Title]: "
                clean_ans = re.sub(r'^(?:-\s*\[.*?\]:\s*|\s*FAQ\s+Q:.*?A:|\s*Q:.*?A:)\s*', '', best_line, flags=re.IGNORECASE).strip()
                if not clean_ans:
                    clean_ans = best_line

                if is_hindi:
                    return f"हमारी जानकारी के अनुसार: {clean_ans}"
                elif is_hinglish:
                    return f"Humare pass info: {clean_ans}"
                return f"{clean_ans}"

        # 5. Unknown Business Fact -> Strict No-Hallucination Fallback
        if is_hindi:
            return "मेरे पास अभी इस बारे में नवीनतम जानकारी उपलब्ध नहीं है। मैं सटीक विवरण के लिए आपको टीम से कनेक्ट करने में मदद कर सकता हूँ।"
        elif is_hinglish:
            return "Mujhe abhi iske baare mein exact information available nahi hai. Main sahi details ke liye aapko team se connect karwa sakta hoon."
        return "I don't have that specific information available right now. I can help connect you with our team for the exact details."
