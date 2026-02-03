import logging
import json
from datetime import datetime
from typing import Optional
import boto3
from botocore.exceptions import ClientError
from ..config.settings import settings


class S3Logger:
    """Logger that saves logs to S3 bucket"""
    
    def __init__(self, name: str = "mcp-server"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, settings.log_level))
        
        # Console handler
        if settings.local_log_enabled:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(getattr(logging, settings.log_level))
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
        
        # S3 client setup
        if settings.s3_log_enabled:
            self.s3_client = boto3.client(
                's3',
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key
            )
            self.bucket_name = settings.s3_bucket_name
            self.log_prefix = settings.s3_log_prefix
        else:
            self.s3_client = None
    
    def _upload_to_s3(self, log_data: dict) -> bool:
        """Upload log entry to S3"""
        if not settings.s3_log_enabled or not self.s3_client:
            return False
        
        try:
            timestamp = datetime.utcnow()
            key = f"{self.log_prefix}{timestamp.strftime('%Y/%m/%d')}/{timestamp.strftime('%H-%M-%S')}-{log_data['level']}.json"
            
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=json.dumps(log_data, indent=2),
                ContentType='application/json'
            )
            return True
        except ClientError as e:
            print(f"Failed to upload log to S3: {e}")
            return False
    
    def log(self, level: str, message: str, extra: Optional[dict] = None):
        """Log a message with optional extra data"""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
            "server": settings.mcp_server_name,
            "version": settings.mcp_server_version
        }
        
        if extra:
            log_data["extra"] = extra
        
        # Log to console
        getattr(self.logger, level.lower())(message, extra=extra or {})
        
        # Upload to S3
        self._upload_to_s3(log_data)
    
    def info(self, message: str, extra: Optional[dict] = None):
        self.log("INFO", message, extra)
    
    def warning(self, message: str, extra: Optional[dict] = None):
        self.log("WARNING", message, extra)
    
    def error(self, message: str, extra: Optional[dict] = None):
        self.log("ERROR", message, extra)
    
    def debug(self, message: str, extra: Optional[dict] = None):
        self.log("DEBUG", message, extra)