from .config.settings import settings
from .utils.s3_logger import S3Logger
from .server import mcp, setup_server

logger = S3Logger("main")


def main():
    """Main entry point"""
    print("=" * 50)
    print(f"Safe MCP Server v{settings.mcp_server_version}")
    print("=" * 50)
    
    # Validate configuration
    print("\nValidating configuration...")
    if not settings.validate_all():
        logger.error("Configuration validation failed")
        print("\n❌ Configuration validation failed. Please check your .env file.")
        return
    
    print("✅ Configuration validated successfully!\n")
    logger.info("Configuration validated")
    
    # Show auth status
    if settings.require_auth:
        print(f"🔒 Authentication: ENABLED")
        allowed = settings.get_allowed_agents()
        if allowed:
            print(f"   Allowed agents: {', '.join(allowed)}")
        else:
            print(f"   Allowed agents: ALL (with valid API key)")
    else:
        print(f"🔓 Authentication: DISABLED")
    print()
    
    # Setup server and register tools
    print("Setting up server and registering tools...")
    setup_server()
    print("✅ Server setup complete!\n")
    
    print("=" * 50)
    print(f"Starting MCP server on http://localhost:{settings.https_port}\n")
    logger.info(f"Starting MCP server on port {settings.https_port}")
    
    # Run server - MCP handles async internally
    mcp.run(
        transport="streamable-http")


if __name__ == "__main__":
    main()