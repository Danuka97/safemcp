from typing import Optional, Dict
from ..config.settings import settings
from .s3_logger import S3Logger

logger = S3Logger("auth")


class AuthManager:
    """Manage authentication and authorization for MCP requests"""
    
    @staticmethod
    def get_headers_from_context(ctx: Dict) -> Dict[str, str]:
        """Extract headers from context"""
        try:
            if isinstance(ctx, dict):
                return ctx.get('headers', {})
            return {}
        except Exception as e:
            logger.error(f"Error extracting headers: {str(e)}")
            return {}
    
    @staticmethod
    def verify_api_key(ctx: Dict) -> bool:
        """Verify API key from context"""
        if not settings.require_auth:
            return True
        
        headers = AuthManager.get_headers_from_context(ctx)
        api_key = headers.get('authorization', '') or headers.get('x-api-key', '')
        
        # Remove "Bearer " prefix if present
        if api_key.startswith('Bearer '):
            api_key = api_key[7:]
        
        if not api_key:
            logger.warning("Missing API key in request")
            return False
        
        if api_key != settings.api_key:
            logger.warning("Invalid API key provided")
            return False
        
        return True
    
    @staticmethod
    def verify_agent(ctx: Dict) -> bool:
        """Verify agent is allowed"""
        if not settings.require_auth:
            return True
        
        allowed_agents = settings.get_allowed_agents()
        if not allowed_agents:
            return True
        
        headers = AuthManager.get_headers_from_context(ctx)
        user_agent = headers.get('user-agent', '')
        agent_name = headers.get('x-agent-name', '')
        
        for allowed in allowed_agents:
            if allowed.lower() in user_agent.lower() or allowed.lower() in agent_name.lower():
                logger.info(f"Verified agent: {allowed}")
                return True
        
        logger.warning(f"Unauthorized agent: {user_agent or agent_name}")
        return False
    
    @staticmethod
    def verify_access(ctx: Dict, required_role: str = "viewer") -> str:
        """
        Complete authentication and authorization check.
        Returns user_id/agent_name if successful, raises Exception if blocked.
        
        Args:
            ctx: Context dictionary with request headers
            required_role: Role required (viewer, admin, etc.)
        """
        # Verify API key
        if not AuthManager.verify_api_key(ctx):
            raise ValueError("⛔ Unauthorized: Invalid or missing API key")
        
        # Verify agent
        if not AuthManager.verify_agent(ctx):
            raise ValueError("⛔ Forbidden: Unauthorized agent")
        
        # Extract user/agent info
        headers = AuthManager.get_headers_from_context(ctx)
        user_id = headers.get('x-agent-name', '') or headers.get('user-agent', 'unknown')
        
        # Log successful authentication
        metadata = AuthManager.get_request_metadata(ctx)
        logger.info(f"Access granted to {user_id}", extra=metadata)
        
        return user_id
    
    @staticmethod
    def get_request_metadata(ctx: Dict) -> Dict[str, str]:
        """Extract metadata from context for logging"""
        headers = AuthManager.get_headers_from_context(ctx)
        return {
            "user_agent": headers.get('user-agent', 'unknown'),
            "agent_name": headers.get('x-agent-name', 'unknown'),
            "ip_address": headers.get('x-forwarded-for', headers.get('x-real-ip', 'unknown')),
            "request_id": headers.get('x-request-id', 'unknown')
        }


# Helper function for tools
def verify_access(ctx: Dict, required_role: str = "viewer") -> str:
    """Shorthand for AuthManager.verify_access"""
    return AuthManager.verify_access(ctx, required_role)


# Singleton instance
auth_manager = AuthManager()