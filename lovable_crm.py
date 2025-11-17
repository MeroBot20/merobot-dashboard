import requests
import json
from datetime import datetime
import time

class LovableCRM:
    def __init__(self, lovable_api_key=None, lovable_bot_url=None):
        self.api_key = lovable_api_key
        self.bot_url = lovable_bot_url
        self.demo_mode = not (lovable_api_key and lovable_bot_url)
        
        if self.demo_mode:
            print("⚠️  Lovable CRM running in DEMO MODE - using simulated responses")
    
    def send_to_lovable_bot(self, customer_message, customer_context=None, conversation_history=None):
        """Send message to Lovable bot and get response"""
        
        if self.demo_mode:
            # Fallback to demo responses if Lovable not configured
            return self._get_demo_response(customer_message)
        
        try:
            payload = {
                "message": customer_message,
                "customer_context": customer_context or {},
                "conversation_history": conversation_history or [],
                "timestamp": datetime.utcnow().isoformat()
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.bot_url,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                bot_response = response.json()
                return bot_response.get('response', 'Thank you for your message!')
            else:
                print(f"Lovable API Error: {response.status_code}")
                return self._get_demo_response(customer_message)
                
        except Exception as e:
            print(f"Error connecting to Lovable: {e}")
            return self._get_demo_response(customer_message)
    
    def _get_demo_response(self, customer_message):
        """Fallback demo responses for MeroBot"""
        message_lower = customer_message.lower()
        
        if any(word in message_lower for word in ['status', 'update', 'where', 'when']):
            return "Hello! I'm MeroBot 🤖 I'll check your order status right away! Could you share your order ID or phone number?"
        elif any(word in message_lower for word in ['track', 'tracking', 'shipped']):
            return "Hi! MeroBot here! 📦 Once your order ships, you'll receive tracking via email. I can check the status if you share your order details!"
        elif any(word in message_lower for word in ['cancel', 'return', 'refund']):
            return "MeroBot assistant here! I can help with cancellation requests. Please share your order ID and our team will assist you."
        elif any(word in message_lower for word in ['thank', 'thanks', 'appreciate']):
            return "You're welcome! This is MeroBot - happy to help. Let me know if you need anything else! 😊"
        elif any(word in message_lower for word in ['hello', 'hi', 'hey']):
            return "Hello! 👋 I'm MeroBot, your AI assistant for MeroBot orders. How can I help you today?"
        elif any(word in message_lower for word in ['price', 'cost', 'how much']):
            return "I'm MeroBot! For pricing information, please check our website or share the specific product you're interested in."
        elif any(word in message_lower for word in ['support', 'help', 'problem']):
            return "MeroBot support here! 🤖 I'll do my best to help. Could you describe the issue you're facing?"
        else:
            return "Thanks for your message! I'm MeroBot 🤖 here to help with your order. Could you share your order details so I can assist you better?"
    
    def send_message(self, platform, recipient_id, message):
        """Send message to platforms - SIMULATION MODE"""
        print(f"\n{'='*50}")
        print(f"📱 MERO BOT MESSAGE SENT:")
        print(f"Platform: {platform.upper()}")
        print(f"To: {recipient_id}")
        print(f"Message: {message}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*50}\n")
        
        # Simulate API delay
        time.sleep(1)
        
       