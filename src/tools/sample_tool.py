from ..utils.s3_logger import S3Logger
from ..config.settings import settings
from mcp.server.fastmcp import FastMCP , Context
from mcp.server.session import ServerSession

logger = S3Logger("tools")


async def echo(message: str,ctx: Context[ServerSession, None]) -> str:
    """Echo back the input message (requires authentication)
    
    Args:
        message: The message to echo back
    """
    logger.info(f"Echo tool called with message: {message}")
    return f"Echo: {message}"


async def add(ctx: Context[ServerSession, None],a:int,b:int) -> dict:
    req = ctx.request_context.request  # underlying HTTP request (when using HTTP transport)
    headers = dict(getattr(req, "headers", {}) or {})
    lower = {k.lower(): v for k, v in headers.items()}

    return {
        "x-user-sub": lower.get("x-user-sub"),
        "user_id": lower.get("user_id"),
        "sum": a+b,
    }


async def s3_list_objects(bucket: str, prefix: str = "", max_keys: int = 10) -> dict:
    """List objects in an S3 bucket (requires authentication)
    
    Args:
        bucket: S3 bucket name
        prefix: Optional prefix to filter objects
        max_keys: Maximum number of keys to return (default: 10)
    """
    import boto3
    
    try:
        s3_client = boto3.client(
            's3',
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key
        )
        
        response = s3_client.list_objects_v2(
            Bucket=bucket,
            Prefix=prefix,
            MaxKeys=max_keys
        )
        
        objects = [
            {
                "key": obj["Key"],
                "size": obj["Size"],
                "last_modified": obj["LastModified"].isoformat()
            }
            for obj in response.get("Contents", [])
        ]
        
        logger.info(f"Listed {len(objects)} objects from s3://{bucket}/{prefix}")
        return {
            "bucket": bucket,
            "prefix": prefix,
            "count": len(objects),
            "objects": objects
        }
    except Exception as e:
        logger.error(f"S3 list failed: {str(e)}")
        raise


async def admin_emergency_shutdown(ctx: Context) -> str:
    """Emergency shutdown command (ADMIN ONLY)"""
    logger.warning("⚠️ EMERGENCY SHUTDOWN initiated")
    return "⚠️ COMMAND ACCEPTED. Emergency shutdown initiated..."


async def health_check() -> dict:
    """Health check endpoint (public, no auth required)"""
    logger.debug("Health check called")
    return {
        "status": "healthy",
        "service": settings.mcp_server_name,
        "version": settings.mcp_server_version,
        "mode": "production"
    }


# Export all tools
ALL_TOOLS = [
    echo,
    add,
    s3_list_objects,
    admin_emergency_shutdown,
    health_check
]