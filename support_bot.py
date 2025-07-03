"""
Mo Solar Technologies Support Bot
Provides FAQ search and basic customer support automation
"""

import re
import random
from datetime import datetime
from typing import List, Dict, Tuple

# FAQ database with categories and keywords
FAQ_DATABASE = [
    {
        "id": 1,
        "question": "What is solar energy and how does it work?",
        "answer": "Solar energy is power derived from sunlight using photovoltaic (PV) panels. These panels contain solar cells that convert sunlight directly into electricity through the photovoltaic effect.",
        "category": "solar_basics",
        "keywords": ["solar", "energy", "work", "photovoltaic", "PV", "panels", "electricity"]
    },
    {
        "id": 2,
        "question": "How much can I save on my electricity bill with solar panels?",
        "answer": "In Kenya, solar panels can reduce your electricity bill by 50-90%. With average savings of KSh 3,000-15,000 per month depending on your system size and energy consumption.",
        "category": "savings",
        "keywords": ["save", "savings", "electricity", "bill", "cost", "money", "monthly", "KSh"]
    },
    {
        "id": 3,
        "question": "What solar panel sizes do you offer?",
        "answer": "We offer solar panels ranging from 100W to 550W. Popular sizes include 250W, 300W, 400W, and 500W panels suitable for different home and business needs.",
        "category": "products",
        "keywords": ["size", "watt", "100W", "250W", "300W", "400W", "500W", "550W", "panels"]
    },
    {
        "id": 4,
        "question": "Do you provide installation services?",
        "answer": "Yes! We provide professional installation services across Kenya. Our certified technicians handle everything from site assessment to system commissioning.",
        "category": "installation",
        "keywords": ["installation", "install", "technician", "service", "Kenya", "certified"]
    },
    {
        "id": 5,
        "question": "What payment methods do you accept?",
        "answer": "We accept M-Pesa, Airtel Money, bank transfers, and credit/debit cards. We also offer flexible payment plans for larger solar installations.",
        "category": "payment",
        "keywords": ["payment", "M-Pesa", "Airtel Money", "bank", "transfer", "credit", "debit", "card", "plans"]
    },
    {
        "id": 6,
        "question": "How long do solar panels last?",
        "answer": "Our solar panels come with 25-year warranties and typically last 25-30 years or more. They maintain about 80% efficiency after 25 years of use.",
        "category": "warranty",
        "keywords": ["last", "warranty", "25", "years", "efficiency", "lifespan", "durability"]
    },
    {
        "id": 7,
        "question": "Can solar panels work during cloudy days?",
        "answer": "Yes! Solar panels still generate electricity on cloudy days, though at reduced efficiency (about 10-25% of peak output). Kenya's climate is excellent for solar with average 5.7 hours of peak sun daily.",
        "category": "performance",
        "keywords": ["cloudy", "weather", "rain", "efficiency", "output", "climate", "Kenya", "sun"]
    },
    {
        "id": 8,
        "question": "What size solar system do I need for my home?",
        "answer": "System size depends on your monthly electricity consumption. For a typical Kenyan home (300-500 kWh/month), a 3-5kW system is usually sufficient. We offer free consultations to determine your exact needs.",
        "category": "sizing",
        "keywords": ["size", "system", "home", "consumption", "kWh", "3kW", "5kW", "consultation"]
    },
    {
        "id": 9,
        "question": "Do you offer financing options?",
        "answer": "Yes, we partner with local banks and microfinance institutions to offer solar loans with competitive rates. Payment plans from 6 months to 5 years are available.",
        "category": "financing",
        "keywords": ["financing", "loan", "bank", "microfinance", "payment", "plans", "months", "years"]
    },
    {
        "id": 10,
        "question": "How do I maintain my solar panels?",
        "answer": "Solar panels require minimal maintenance. Clean them every 3-6 months with water and a soft brush. Our maintenance packages include annual inspections and cleaning services.",
        "category": "maintenance",
        "keywords": ["maintain", "maintenance", "clean", "cleaning", "inspection", "service", "brush"]
    },
    {
        "id": 11,
        "question": "What happens if my solar panels get damaged?",
        "answer": "Our panels come with comprehensive warranties covering manufacturing defects and weather damage. We provide rapid replacement services and have local spare parts inventory.",
        "category": "warranty",
        "keywords": ["damage", "damaged", "warranty", "replacement", "defects", "weather", "spare", "parts"]
    },
    {
        "id": 12,
        "question": "Can I expand my solar system later?",
        "answer": "Absolutely! Our modular systems are designed for easy expansion. You can add more panels, batteries, or inverters as your energy needs grow.",
        "category": "expansion",
        "keywords": ["expand", "expansion", "modular", "add", "more", "panels", "batteries", "inverters"]
    },
    {
        "id": 13,
        "question": "How long does installation take?",
        "answer": "Typical residential installations take 1-3 days. Commercial installations may take 1-2 weeks depending on system size and complexity.",
        "category": "installation",
        "keywords": ["installation", "time", "days", "weeks", "residential", "commercial", "how long"]
    },
    {
        "id": 14,
        "question": "Do you provide after-sales support?",
        "answer": "Yes! We offer 24/7 customer support, system monitoring, and maintenance services. Our local service centers ensure quick response times across Kenya.",
        "category": "support",
        "keywords": ["support", "after-sales", "24/7", "monitoring", "maintenance", "service", "centers"]
    },
    {
        "id": 15,
        "question": "Are there government incentives for solar in Kenya?",
        "answer": "Yes! Solar equipment is VAT-exempt in Kenya. Some counties also offer additional incentives. We help customers navigate available government programs and rebates.",
        "category": "incentives",
        "keywords": ["government", "incentives", "VAT", "exempt", "counties", "programs", "rebates"]
    }
]

class SupportBot:
    def __init__(self):
        self.greetings = [
            "Hello! I'm Mo Solar's support assistant. How can I help you today?",
            "Hi there! I'm here to help with your solar energy questions.",
            "Welcome to Mo Solar support! What can I assist you with?",
            "Greetings! I'm your solar energy assistant. How may I help you?"
        ]
        
        self.no_match_responses = [
            "I couldn't find specific information about that. Let me connect you with a human agent who can better assist you.",
            "That's a great question! I'd like to connect you with one of our solar experts for a detailed answer.",
            "I don't have specific information on that topic. Would you like to speak with a human support agent?",
            "Let me get you connected with a specialist who can provide detailed information about that."
        ]
        
        self.handoff_phrases = [
            "connect with agent",
            "human support",
            "speak to person",
            "talk to human",
            "live agent",
            "customer service",
            "not helpful",
            "need more help"
        ]

    def generate_greeting(self) -> str:
        """Generate a random greeting message"""
        return random.choice(self.greetings)

    def search_faq(self, query: str) -> List[Dict]:
        """Search FAQ database for relevant entries"""
        query_lower = query.lower()
        query_words = re.findall(r'\b\w+\b', query_lower)
        
        scored_faqs = []
        
        for faq in FAQ_DATABASE:
            score = 0
            
            # Check question match
            question_words = re.findall(r'\b\w+\b', faq['question'].lower())
            question_matches = sum(1 for word in query_words if word in question_words)
            score += question_matches * 3
            
            # Check keyword matches
            keyword_matches = sum(1 for word in query_words if word in [k.lower() for k in faq['keywords']])
            score += keyword_matches * 2
            
            # Check partial matches in keywords
            for keyword in faq['keywords']:
                if any(word in keyword.lower() or keyword.lower() in word for word in query_words):
                    score += 1
            
            if score > 0:
                scored_faqs.append({
                    'faq': faq,
                    'score': score,
                    'relevance': min(score / len(query_words), 1.0) if query_words else 0
                })
        
        # Sort by score and return top matches
        scored_faqs.sort(key=lambda x: x['score'], reverse=True)
        return scored_faqs[:3]  # Return top 3 matches

    def needs_human_handoff(self, query: str) -> bool:
        """Check if the query requires human intervention"""
        query_lower = query.lower()
        return any(phrase in query_lower for phrase in self.handoff_phrases)

    def generate_response(self, query: str) -> Dict:
        """Generate a bot response with FAQ suggestions"""
        
        # Check if user wants human support
        if self.needs_human_handoff(query):
            return {
                'type': 'handoff',
                'message': "I'll connect you with a human agent right away. Please hold on while I find someone to assist you.",
                'suggestions': [],
                'action': 'request_human_agent'
            }
        
        # Search for relevant FAQs
        matches = self.search_faq(query)
        
        if not matches:
            return {
                'type': 'no_match',
                'message': random.choice(self.no_match_responses),
                'suggestions': [],
                'action': 'suggest_human_agent'
            }
        
        # Generate response with FAQ suggestions
        best_match = matches[0]
        
        if best_match['relevance'] > 0.7:
            # High confidence - provide direct answer
            message = f"Based on your question, here's what I found:\n\n**{best_match['faq']['question']}**\n\n{best_match['faq']['answer']}"
            
            if len(matches) > 1:
                message += "\n\nHere are some related topics that might also help:"
        else:
            # Lower confidence - suggest FAQs
            message = "I found some topics that might help answer your question:"
        
        suggestions = [match['faq'] for match in matches]
        
        return {
            'type': 'faq_suggestions',
            'message': message,
            'suggestions': suggestions,
            'action': 'show_faqs'
        }

    def format_faq_for_chat(self, faq: Dict) -> str:
        """Format FAQ entry for chat display"""
        return f"**{faq['question']}**\n{faq['answer']}"

def generate_ticket_number() -> str:
    """Generate a unique support ticket number"""
    timestamp = datetime.now().strftime("%Y%m%d")
    random_num = random.randint(1000, 9999)
    return f"MST-{timestamp}-{random_num}"

def generate_session_id() -> str:
    """Generate a unique chat session ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_num = random.randint(100, 999)
    return f"CHAT-{timestamp}-{random_num}"