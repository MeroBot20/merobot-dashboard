import openai
import json
from datetime import datetime
import requests

class AICRM:
    def __init__(self, api_key):
        openai.api_key = api_key
        self.templates = {
            'order_confirmation': """
            Hi {customer_name}! 👋 Thank you for your order! 
            
            Order Details:
            {product_details}
            Quantity: {quantity}
            Total: ${total_amount}
            
            Your order is now being processed. We'll update you shortly!
            """,
            
            'shipping_update': """
            Hi {customer_name}! Great news! 🎉
            
            Your order has been shipped and is on its way!
            Tracking details will be shared soon.
            
            Thank you for choosing us!
            """,
            
            'delay_notification': """
            Hi {customer_name},
            
            We wanted to update you about your order. There's a slight delay in processing, but we're working on it!
            
            Expected resolution: {expected_date}
            
            We appreciate your patience! 🙏
            """
        }
    
    def generate_response(self, customer_message, order_context=None, conversation_history=None):
        """Generate AI response for customer queries"""
        
        system_prompt = """
        You are a friendly customer service representative for a business. 
        Be helpful, empathetic, and professional. 
        Keep responses concise but warm.
        """
        
        context = f"""
        Order Context: {order_context}
        Previous Conversation: {conversation_history[-5:] if conversation_history else 'No previous conversation'}
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Customer message: {customer_message}\n\n{context}"}
                ],
                max_tokens=150,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            return "Thank you for your message! Our team will get back to you shortly."
    
    def send_message(self, platform, recipient_id, message):
        """Send message to different platforms"""
        # This is a simplified version - you'll need to integrate with actual platform APIs
        print(f"Sending message to {recipient_id} on {platform}: {message}")
        
        # Placeholder for actual platform integration
        if platform == 'whatsapp':
            return self._send_whatsapp(recipient_id, message)
        elif platform == 'instagram':
            return self._send_instagram(recipient_id, message)
        else:
            return {"status": "success", "message": "Message would be sent via " + platform}
    
    def _send_whatsapp(self, recipient_id, message):
        # Implement WhatsApp Business API integration
        # This is a placeholder
        print(f"WHATSAPP: Sending to {recipient_id}: {message}")
        return {"status": "success", "message_id": "wa_123"}
    
    def _send_instagram(self, recipient_id, message):
        # Implement Instagram Graph API integration
        # This is a placeholder
        print(f"INSTAGRAM: Sending to {recipient_id}: {message}")
        return {"status": "success", "message_id": "ig_123"}