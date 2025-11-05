"""
WebSocket consumers for real-time market data.
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Cryptocurrency


class PriceConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time price updates."""
    
    async def connect(self):
        await self.channel_layer.group_add(
            'prices',
            self.channel_name
        )
        await self.accept()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            'prices',
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle incoming messages."""
        data = json.loads(text_data)
        message = data['message']
        
        # Echo back or process message
        await self.send(text_data=json.dumps({
            'message': message
        }))
    
    async def price_update(self, event):
        """Send price update to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'price_update',
            'data': event['data']
        }))

