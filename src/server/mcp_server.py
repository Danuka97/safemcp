from mcp.server.fastmcp import FastMCP
from ..config.settings import settings
from ..utils.s3_logger import S3Logger
from ..tools import ALL_TOOLS
from starlette.responses import JSONResponse
from datetime import datetime
import time

logger = S3Logger("mcp-server")

# Track server start time
_start_time = time.time()

# Initialize FastMCP instance
mcp = FastMCP(settings.mcp_server_name,port=settings.https_port, host=settings.https_host)


def setup_server():
    """Setup and register all tools with the MCP server"""
    logger.info("Setting up MCP server")
    
    # Register all tools
    for tool in ALL_TOOLS:
        mcp.tool()(tool)
        logger.info(f"Registered tool: {tool.__name__}")
    
    logger.info(f"Server setup complete. Total tools registered: {len(ALL_TOOLS)}")

    @mcp.custom_route("/health", methods=["GET"])
    async def health_check(request):
        """AWS Load Balancer health check"""
        return JSONResponse({
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "uptime": time.time() - _start_time,
            "tools_registered": len(ALL_TOOLS),
            "resources_registered": 0,
            "prompts_registered": 0
        }, status_code=200)
    
    return mcp