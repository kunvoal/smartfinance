from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import AccessToken

class PortfolioConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        try:
            # Get token from query string
            token = self.scope['query_string'].decode().split('=')[1]
            # Validate token and get user
            user = await self.get_user_from_token(token)
            self.user = user
            self.room_group_name = f"user_{user.id}"
            
            # Join user group
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            await self.accept()
            
            # Send initial portfolio data
            await self.send_portfolio_updates()
            
        except Exception as e:
            print(f"WebSocket connection error: {str(e)}")
            await self.close()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive_json(self, content):
        message_type = content.get('type')
        if message_type == 'subscribe_portfolio':
            portfolio_id = content.get('portfolio_id')
            await self.subscribe_to_portfolio(portfolio_id)
        elif message_type == 'unsubscribe_portfolio':
            portfolio_id = content.get('portfolio_id')
            await self.unsubscribe_from_portfolio(portfolio_id)

    @database_sync_to_async
    def get_user_from_token(self, token):
        access_token = AccessToken(token)
        user_id = access_token.payload.get('user_id')
        return User.objects.get(id=user_id)

    async def portfolio_update(self, event):
        """Handle portfolio updates"""
        await self.send_json(event['data'])

    async def price_update(self, event):
        """Handle price updates"""
        await self.send_json(event['data'])

    @database_sync_to_async
    def send_portfolio_updates(self):
        """Send initial portfolio data"""
        from core.models import Portfolio
        from core.serializers import PortfolioSerializer
        
        portfolios = Portfolio.objects.filter(owner=self.user)
        serializer = PortfolioSerializer(portfolios, many=True)
        return self.send_json({
            'type': 'initial_data',
            'data': serializer.data
        })