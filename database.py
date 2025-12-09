"""
Database models for Volume Testing Tool
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class TestData(db.Model):
    """Store test data for volume tests (cédulas, cuentas, etc.)"""
    __tablename__ = 'test_data'
    
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False, index=True)  # naturales, juridicos, cuentas_20, cuentas_12
    data_type = db.Column(db.String(50), nullable=False)  # cedula, cuenta, monto, etc.
    value = db.Column(db.String(200), nullable=False)
    meta_json = db.Column(db.Text)  # JSON with additional info (tipo_doc, etc.)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<TestData {self.category}:{self.data_type}={self.value}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'category': self.category,
            'data_type': self.data_type,
            'value': self.value,
            'metadata': json.loads(self.meta_json) if self.meta_json else {},
            'active': self.active
        }


class TestConfig(db.Model):
    """Store test configurations"""
    __tablename__ = 'test_configs'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    environment = db.Column(db.String(20), nullable=False)  # development, qa
    config_data = db.Column(db.Text, nullable=False)  # JSON with test definition
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.String(100))
    
    def __repr__(self):
        return f'<TestConfig {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'environment': self.environment,
            'config_data': json.loads(self.config_data),
            'created_at': self.created_at.isoformat()
        }


class TestResult(db.Model):
    """Store test execution results"""
    __tablename__ = 'test_results'
    
    id = db.Column(db.Integer, primary_key=True)
    test_name = db.Column(db.String(100), nullable=False)
    environment = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # running, completed, failed
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime)
    duration = db.Column(db.Integer)  # seconds
    
    # Test parameters
    num_users = db.Column(db.Integer)
    spawn_rate = db.Column(db.Float)
    
    # Results metrics
    total_requests = db.Column(db.Integer, default=0)
    failed_requests = db.Column(db.Integer, default=0)
    avg_response_time = db.Column(db.Float)
    min_response_time = db.Column(db.Float)
    max_response_time = db.Column(db.Float)
    requests_per_second = db.Column(db.Float)
    
    # Analysis
    analysis = db.Column(db.Text)  # JSON with detailed analysis
    recommendations = db.Column(db.Text)  # JSON with recommendations
    
    # Files
    report_path = db.Column(db.String(500))
    log_path = db.Column(db.String(500))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<TestResult {self.test_name} - {self.status}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'test_name': self.test_name,
            'environment': self.environment,
            'status': self.status,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration': self.duration,
            'num_users': self.num_users,
            'spawn_rate': self.spawn_rate,
            'total_requests': self.total_requests,
            'failed_requests': self.failed_requests,
            'failure_rate': round((self.failed_requests / self.total_requests * 100), 2) if self.total_requests > 0 else 0,
            'avg_response_time': self.avg_response_time,
            'min_response_time': self.min_response_time,
            'max_response_time': self.max_response_time,
            'requests_per_second': self.requests_per_second,
            'analysis': json.loads(self.analysis) if self.analysis else {},
            'recommendations': json.loads(self.recommendations) if self.recommendations else [],
            'report_path': self.report_path,
            'log_path': self.log_path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class TestScenario(db.Model):
    """Test Scenario configuration managed by Admin"""
    __tablename__ = 'test_scenarios'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))
    
    # NEW: Environment FK (replaces hardcoded enum)
    environment_id = db.Column(db.Integer, db.ForeignKey('test_environment.id'), nullable=True)
    
    # NEW: Multi-endpoint support
    is_multi_endpoint = db.Column(db.Boolean, default=False)
    
    # NEW: Version control
    version = db.Column(db.Integer, default=1)
    status = db.Column(db.String(20), default='active')  # draft, active, archived
    
    # LEGACY: Keep for backward compatibility (will be deprecated)
    config_json = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    active = db.Column(db.Boolean, default=True)
    
    # Relationships
    endpoints = db.relationship('EndpointConfig', backref='scenario', lazy=True, cascade='all, delete-orphan')
    
    def is_legacy(self):
        """Check if scenario uses old config_json format"""
        return self.config_json is not None and len(self.endpoints) == 0

    def to_dict(self):
        result = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'active': self.active,
            'environment_id': self.environment_id,
            'is_multi_endpoint': self.is_multi_endpoint,
            'version': self.version,
            'status': self.status
        }
        
        # Include legacy config if present
        if self.config_json:
            result['config'] = json.loads(self.config_json)
        
        return result


class TestEnvironment(db.Model):
    """Test environments (Development, QA, Staging, etc.)"""
    __tablename__ = 'test_environment'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False, index=True)  # 'development', 'qa'
    name = db.Column(db.String(100), nullable=False)  # 'Desarrollo', 'Calidad'
    base_url = db.Column(db.String(500), nullable=False)
    auth_config = db.Column(db.Text)  # JSON: credentials, headers, tokens
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    scenarios = db.relationship('TestScenario', backref='environment', lazy=True)
    endpoints = db.relationship('EndpointConfig', backref='environment', lazy=True)
    data_pools = db.relationship('DataPool', backref='environment', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'key': self.key,
            'name': self.name,
            'base_url': self.base_url,
            'auth_config': json.loads(self.auth_config) if self.auth_config else {},
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class DataPool(db.Model):
    """Dynamic data pools for test execution (100% agnostic)"""
    __tablename__ = 'data_pool'
    
    id = db.Column(db.Integer, primary_key=True)
    label = db.Column(db.String(100), unique=True, nullable=False, index=True)  # 'cedulas_vzla', 'productos_activos'
    description = db.Column(db.Text)
    data_type = db.Column(db.String(20), default='simple')  # 'simple' or 'structured'
    environment_id = db.Column(db.Integer, db.ForeignKey('test_environment.id'), nullable=True)
    created_by = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    items = db.relationship('DataPoolItem', backref='pool', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_items=False):
        result = {
            'id': self.id,
            'label': self.label,
            'description': self.description,
            'data_type': self.data_type,
            'environment_id': self.environment_id,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'item_count': len(self.items) if self.items else 0
        }
        
        if include_items:
            result['items'] = [item.to_dict() for item in self.items]
        
        return result


class DataPoolItem(db.Model):
    """Individual values in a data pool"""
    __tablename__ = 'data_pool_item'
    
    id = db.Column(db.Integer, primary_key=True)
    pool_id = db.Column(db.Integer, db.ForeignKey('data_pool.id'), nullable=False, index=True)
    value_json = db.Column(db.Text, nullable=False)  # Stores ANY value: string, number, object
    is_active = db.Column(db.Boolean, default=True)
    usage_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'pool_id': self.pool_id,
            'value': json.loads(self.value_json) if self.value_json else None,
            'is_active': self.is_active,
            'usage_count': self.usage_count,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def get_value(self):
        """Parse and return the actual value"""
        return json.loads(self.value_json) if self.value_json else None


class EndpointConfig(db.Model):
    """Configuration for individual API endpoints"""
    __tablename__ = 'endpoint_config'
    
    id = db.Column(db.Integer, primary_key=True)
    scenario_id = db.Column(db.Integer, db.ForeignKey('test_scenarios.id'), nullable=True)
    name = db.Column(db.String(200), nullable=False)
    path = db.Column(db.String(500), nullable=False)  # '/api/producto/v1/consulta'
    method = db.Column(db.String(10), default='POST')  # GET, POST, PUT, DELETE, PATCH
    weight = db.Column(db.Integer, default=50)  # Locust weight (1-100)
    environment_id = db.Column(db.Integer, db.ForeignKey('test_environment.id'), nullable=True)
    execution_order = db.Column(db.Integer, default=1)  # For sequential multi-endpoint tests
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Relationships
    fields = db.relationship('JsonFieldMetadata', backref='endpoint', lazy=True, cascade='all, delete-orphan')
    template = db.relationship('JsonTemplate', backref='endpoint', uselist=False, cascade='all, delete-orphan')
    
    def to_dict(self, include_fields=False, include_template=False):
        result = {
            'id': self.id,
            'scenario_id': self.scenario_id,
            'name': self.name,
            'path': self.path,
            'method': self.method,
            'weight': self.weight,
            'environment_id': self.environment_id,
            'execution_order': self.execution_order,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_fields:
            result['fields'] = [field.to_dict() for field in self.fields]
        
        if include_template and self.template:
            result['template'] = self.template.to_dict()
        
        return result


class JsonFieldMetadata(db.Model):
    """Metadata for JSON fields (100% flexible, no assumptions)"""
    __tablename__ = 'json_field_metadata'
    
    id = db.Column(db.Integer, primary_key=True)
    endpoint_config_id = db.Column(db.Integer, db.ForeignKey('endpoint_config.id'), nullable=False, index=True)
    
    # Field identification
    field_path = db.Column(db.Text, nullable=False)  # "cliente.cedula", "items[0].sku"
    field_type = db.Column(db.String(20))  # string, number, boolean, array, object, null
    
    # Value strategy (CORE OF THE SYSTEM)
    value_strategy = db.Column(db.String(20), nullable=False)  # FIXED, USER_INPUT, POOL, POOL_PROPERTY, EXPRESSION
    
    # Strategy-specific configurations
    default_value = db.Column(db.Text)  # For FIXED and USER_INPUT
    pool_id = db.Column(db.Integer, db.ForeignKey('data_pool.id'))  # For POOL and POOL_PROPERTY
    pool_property_path = db.Column(db.String(200))  # For POOL_PROPERTY: extract "nombre" from object
    expression = db.Column(db.Text)  # For EXPRESSION: "{{timestamp}}", "{{uuid}}"
    
    # UI configuration (for USER_INPUT only)
    input_type = db.Column(db.String(20), default='text')  # text, number, select, date, textarea
    input_constraints = db.Column(db.Text)  # JSON: {"min": 0, "max": 999, "options": [...]}
    display_label = db.Column(db.String(200))
    display_order = db.Column(db.Integer, default=0)
    help_text = db.Column(db.Text)
    
    # Validation
    is_required = db.Column(db.Boolean, default=False)
    validation_rule = db.Column(db.Text)  # JSON: {"regex": "...", "custom": "..."}
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    pool = db.relationship('DataPool', backref='field_metadata', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'endpoint_config_id': self.endpoint_config_id,
            'field_path': self.field_path,
            'field_type': self.field_type,
            'value_strategy': self.value_strategy,
            'default_value': self.default_value,
            'pool_id': self.pool_id,
            'pool_property_path': self.pool_property_path,
            'expression': self.expression,
            'input_type': self.input_type,
            'input_constraints': json.loads(self.input_constraints) if self.input_constraints else {},
            'display_label': self.display_label,
            'display_order': self.display_order,
            'help_text': self.help_text,
            'is_required': self.is_required,
            'validation_rule': json.loads(self.validation_rule) if self.validation_rule else {},
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class JsonTemplate(db.Model):
    """JSON template for endpoints (optional - alternative to building from fields)"""
    __tablename__ = 'json_template'
    
    id = db.Column(db.Integer, primary_key=True)
    endpoint_config_id = db.Column(db.Integer, db.ForeignKey('endpoint_config.id'), unique=True, nullable=False)
    template_json = db.Column(db.Text, nullable=False)  # Full JSON with placeholders
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'endpoint_config_id': self.endpoint_config_id,
            'template': json.loads(self.template_json) if self.template_json else {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class EndpointAssertion(db.Model):
    """Assertions/Validations for functional testing of endpoints"""
    __tablename__ = 'endpoint_assertions'
    
    id = db.Column(db.Integer, primary_key=True)
    endpoint_config_id = db.Column(db.Integer, db.ForeignKey('endpoint_config.id'), nullable=False)
    
    # Assertion type: 'status_code', 'json_path', 'response_time', 'contains', 'regex'
    assertion_type = db.Column(db.String(50), nullable=False)
    
    # Configuration based on type
    json_path = db.Column(db.String(200))  # For json_path type: "$.data.numeroCuenta"
    operator = db.Column(db.String(20))  # 'equals', 'not_null', 'contains', 'greater_than', 'less_than'
    expected_value = db.Column(db.String(500))  # Expected value
    
    # Description
    description = db.Column(db.String(200))  # Human-readable description
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    active = db.Column(db.Boolean, default=True)
    
    # Relationship
    endpoint = db.relationship('EndpointConfig', backref='assertions')
    
    def to_dict(self):
        return {
            'id': self.id,
            'endpoint_config_id': self.endpoint_config_id,
            'assertion_type': self.assertion_type,
            'json_path': self.json_path,
            'operator': self.operator,
            'expected_value': self.expected_value,
            'description': self.description,
            'active': self.active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


def init_db(app):
    """Initialize database with app context"""
    db.init_app(app)
    with app.app_context():
        db.create_all()
        print("Database initialized successfully")
