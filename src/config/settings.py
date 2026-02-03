import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field, validator

# Get the project root directory (safemcp folder)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"

# Explicitly load environment variables from .env file
load_dotenv(dotenv_path=ENV_FILE, override=True)

# Debug: Print if .env file exists and loaded
if ENV_FILE.exists():
    print(f"✓ Loading .env from: {ENV_FILE}")
else:
    print(f"⚠️  .env file not found at: {ENV_FILE}")


class Settings(BaseModel):
    """Application settings loaded from environment variables"""
    
    # AWS Configuration
    aws_region: str = Field(default="us-east-1")
    aws_access_key_id: Optional[str] = Field(default=None)
    aws_secret_access_key: Optional[str] = Field(default=None)
    s3_bucket_name: str = Field(...)
    s3_log_prefix: str = Field(default="mcp-logs/")
    
    # MCP Server Configuration
    mcp_server_name: str = Field(default="safe-mcp-server")
    mcp_server_version: str = Field(default="1.0.0")
    
    # HTTP Server Configuration
    https_host: str = Field(default="127.0.0.1")
    https_port: int = Field(default=3000)
    
    # Authentication Configuration
    require_auth: bool = Field(default=True)
    api_key: Optional[str] = Field(default=None)
    allowed_agents: str = Field(default="")
    
    # Logging Configuration
    log_level: str = Field(default="INFO")
    local_log_enabled: bool = Field(default=True)
    s3_log_enabled: bool = Field(default=True)
    
    class Config:
        # Read from environment variables
        case_sensitive = False
        
        @classmethod
        def customise_sources(
            cls,
            init_settings,
            env_settings,
            file_secret_settings,
        ):
            return (
                init_settings,
                env_settings,
                file_secret_settings,
            )
    
    @validator('log_level')
    def validate_log_level(cls, v):
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f'log_level must be one of {valid_levels}')
        return v.upper()
    
    @validator('s3_bucket_name')
    def validate_s3_bucket_name(cls, v):
        if not v:
            raise ValueError('S3_BUCKET_NAME is required')
        return v
    
    def get_allowed_agents(self) -> list:
        """Get list of allowed agent names"""
        if not self.allowed_agents:
            return []
        return [agent.strip() for agent in self.allowed_agents.split(',')]
    
    def validate_aws_credentials(self) -> bool:
        """Validate AWS credentials are available"""
        import boto3
        try:
            sts = boto3.client(
                'sts',
                region_name=self.aws_region,
                aws_access_key_id=self.aws_access_key_id,
                aws_secret_access_key=self.aws_secret_access_key
            )
            sts.get_caller_identity()
            return True
        except Exception as e:
            print(f"AWS credential validation failed: {e}")
            return False
    
    def validate_s3_bucket(self) -> bool:
        """Validate S3 bucket exists and is accessible"""
        import boto3
        try:
            s3 = boto3.client(
                's3',
                region_name=self.aws_region,
                aws_access_key_id=self.aws_access_key_id,
                aws_secret_access_key=self.aws_secret_access_key
            )
            s3.head_bucket(Bucket=self.s3_bucket_name)
            return True
        except Exception as e:
            print(f"S3 bucket validation failed: {e}")
            return False
    
    def validate_all(self) -> bool:
        """Run all validations"""
        # Skip validations if S3 logging is disabled
        if not self.s3_log_enabled:
            print("⚠️  S3 logging disabled - skipping AWS validations")
            return True
        
        validations = [
            ("AWS Credentials", self.validate_aws_credentials),
            ("S3 Bucket", self.validate_s3_bucket),
        ]
        
        all_valid = True
        for name, validator in validations:
            print(f"Validating {name}...", end=" ")
            if validator():
                print("✓")
            else:
                print("✗")
                all_valid = False
        
        return all_valid


# Singleton instance
try:
    settings = Settings(
        aws_region=os.getenv("AWS_REGION", "us-east-1"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        s3_bucket_name=os.getenv("S3_BUCKET_NAME", "default-bucket"),
        s3_log_prefix=os.getenv("S3_LOG_PREFIX", "mcp-logs/"),
        mcp_server_name=os.getenv("MCP_SERVER_NAME", "safe-mcp-server"),
        mcp_server_version=os.getenv("MCP_SERVER_VERSION", "1.0.0"),
        https_host=os.getenv("HTTPS_HOST", "127.0.0.1"),
        https_port=int(os.getenv("HTTPS_PORT", "3000")),
        require_auth=os.getenv("REQUIRE_AUTH", "true").lower() == "true",
        api_key=os.getenv("API_KEY"),
        allowed_agents=os.getenv("ALLOWED_AGENTS", ""),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        local_log_enabled=os.getenv("LOCAL_LOG_ENABLED", "true").lower() == "true",
        s3_log_enabled=os.getenv("S3_LOG_ENABLED", "true").lower() == "true",
    )
    print("✓ Settings loaded successfully")
except Exception as e:
    print(f"✗ Failed to load settings: {e}")
    raise