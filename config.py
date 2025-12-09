"""
Configuration module for Volume Testing Tool
Manages environment configurations and API endpoints
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///volumetria.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_UPLOAD_SIZE', 10 * 1024 * 1024))  # 10MB default
    
    # Email configuration
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    EMAIL_FROM = os.getenv('EMAIL_FROM', 'volumetria@novumideas.com')
    
    # Google Chat
    GOOGLE_CHAT_WEBHOOK = os.getenv('GOOGLE_CHAT_WEBHOOK', '')
    
    # Application settings
    RESULTS_RETENTION_DAYS = int(os.getenv('RESULTS_RETENTION_DAYS', 30))
    UPLOAD_FOLDER = 'uploads'
    RESULTS_FOLDER = 'test_results'
    LOCUST_FILES_FOLDER = 'locust_files'


class EnvironmentConfig:
    """Environment-specific configurations for testing"""
    
    ENVIRONMENTS = {
        'development': {
            'name': 'Desarrollo',
            'url': 'http://linkagems-testing-dev-lb-1939586112.us-east-1.elb.amazonaws.com',
            'api_key': 'd9069f26630e11f0a0860ebc29d32ae9',
            'auth_endpoint': '/api/v1/auth/login',
            'credentials': {
                'channel': 'WEB',
                'password': 'password123'
            }
        },
        'qa': {
            'name': 'Calidad',
            'url': 'http://linkagems-qa-lb-808448783.us-east-1.elb.amazonaws.com',
            'api_key': '1f4fdb0da86811f0a0860ebc29d32ae9',
            'auth_endpoint': '/api/v1/auth/login',
            'credentials': {
                'channel': 'WEB',
                'password': 'password123'
            }
        }
    }
    
    @classmethod
    def get_environment(cls, env_name):
        """Get environment configuration by name"""
        return cls.ENVIRONMENTS.get(env_name)
    
    @classmethod
    def list_environments(cls):
        """List all available environments"""
        return [
            {'key': key, 'name': config['name'], 'url': config['url']}
            for key, config in cls.ENVIRONMENTS.items()
        ]
