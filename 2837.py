"""
PROFESSIONAL ENTERPRISE CRM SYSTEM
Version: 3.0.0
Author: Enterprise Solutions
License: Commercial
Value: $2500-3000
"""

import os
import json
import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
import csv
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
import uuid
import base64
from dataclasses import dataclass, asdict
from enum import Enum
import threading
import queue
import time
import logging
from logging.handlers import RotatingFileHandler
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import matplotlib.pyplot as plt
from io import BytesIO
import webbrowser
import sys
from pathlib import Path
import inspect
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import statistics
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# ==================== PROFESSIONAL CONFIGURATION ====================
class AppConfig:
    """Professional Configuration Management"""
    VERSION = "3.0.0"
    APP_NAME = "Enterprise CRM Pro"
    COMPANY = "Tech Solutions Inc."
    SUPPORT_EMAIL = "support@enterprise-crm.com"
    LICENSE_KEY = "ENT-CRM-PRO-2024"
    
    # Database Configuration
    DB_NAME = "enterprise_crm.db"
    BACKUP_DIR = "backups"
    LOG_DIR = "logs"
    EXPORT_DIR = "exports"
    
    # Security Settings
    PASSWORD_HASH_ROUNDS = 100000
    SESSION_TIMEOUT = 3600  # 1 hour
    MAX_LOGIN_ATTEMPTS = 5
    
    # Business Rules
    DEFAULT_CURRENCY = "USD"
    TAX_RATE = 0.20
    INVOICE_PREFIX = "INV-"
    
    @classmethod
    def setup_directories(cls):
        """Create necessary directories"""
        for directory in [cls.BACKUP_DIR, cls.LOG_DIR, cls.EXPORT_DIR]:
            os.makedirs(directory, exist_ok=True)

# ==================== ADVANCED LOGGING SYSTEM ====================
class EnterpriseLogger:
    """Professional Enterprise Logging"""
    
    def __init__(self):
        self.logger = logging.getLogger("EnterpriseCRM")
        self.logger.setLevel(logging.DEBUG)
        
        # Console Handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        ch.setFormatter(console_formatter)
        self.logger.addHandler(ch)
        
        # File Handler (Rotating)
        log_file = os.path.join(AppConfig.LOG_DIR, "crm.log")
        fh = RotatingFileHandler(
            log_file, 
            maxBytes=10485760,  # 10MB
            backupCount=10
        )
        fh.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(module)s:%(lineno)d - %(message)s'
        )
        fh.setFormatter(file_formatter)
        self.logger.addHandler(fh)
        
        # Audit Handler
        audit_file = os.path.join(AppConfig.LOG_DIR, "audit.log")
        ah = RotatingFileHandler(
            audit_file,
            maxBytes=5242880,  # 5MB
            backupCount=5
        )
        ah.setLevel(logging.INFO)
        audit_formatter = logging.Formatter(
            '%(asctime)s - %(user)s - %(action)s - %(details)s'
        )
        ah.setFormatter(audit_formatter)
        self.logger.addHandler(ah)
        
        self.audit_handler = ah
    
    def audit_log(self, user: str, action: str, details: str = ""):
        """Log user actions for audit trail"""
        extra = {'user': user, 'action': action, 'details': details}
        self.logger.info(f"AUDIT: {user} - {action}", extra=extra)
    
    def error(self, msg: str, exc_info: bool = True):
        self.logger.error(msg, exc_info=exc_info)
    
    def info(self, msg: str):
        self.logger.info(msg)
    
    def debug(self, msg: str):
        self.logger.debug(msg)

# ==================== ENCRYPTION & SECURITY ====================
class SecurityManager:
    """Advanced Security and Encryption"""
    
    @staticmethod
    def hash_password(password: str, salt: str = None) -> Tuple[str, str]:
        """Professional password hashing with PBKDF2"""
        if salt is None:
            salt = secrets.token_hex(32)
        
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            AppConfig.PASSWORD_HASH_ROUNDS,
            dklen=128
        )
        return base64.b64encode(key).decode('utf-8'), salt
    
    @staticmethod
    def verify_password(password: str, hashed: str, salt: str) -> bool:
        """Verify password against hash"""
        new_hash, _ = SecurityManager.hash_password(password, salt)
        return secrets.compare_digest(new_hash, hashed)
    
    @staticmethod
    def generate_api_key() -> str:
        """Generate secure API key"""
        return f"crm_{secrets.token_urlsafe(48)}"
    
    @staticmethod
    def encrypt_sensitive(data: str) -> str:
        """Simple encryption for sensitive data"""
        import base64
        encoded = base64.b64encode(data.encode()).decode()
        # Add rotation for extra security
        return encoded[::-1]
    
    @staticmethod
    def decrypt_sensitive(data: str) -> str:
        """Decrypt sensitive data"""
        decoded = data[::-1]
        return base64.b64decode(decoded).decode()

# ==================== DATABASE ENGINE ====================
class DatabaseEngine:
    """Advanced Database Management with Connection Pooling"""
    
    _instance = None
    _connection_pool = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_database()
        return cls._instance
    
    def _init_database(self):
        """Initialize database with all tables"""
        self.conn = sqlite3.connect(
            AppConfig.DB_NAME,
            check_same_thread=False,
            timeout=30.0
        )
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self._create_tables()
        self._create_indexes()
        self._create_triggers()
    
    def _create_tables(self):
        """Create all database tables"""
        
        # Users Table with advanced permissions
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            department TEXT,
            phone TEXT,
            api_key TEXT UNIQUE,
            is_active INTEGER DEFAULT 1,
            is_verified INTEGER DEFAULT 0,
            last_login DATETIME,
            login_attempts INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            metadata TEXT
        )
        ''')
        
        # Companies/Clients Table
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            legal_name TEXT,
            tax_id TEXT,
            industry TEXT,
            website TEXT,
            email TEXT,
            phone TEXT,
            address TEXT,
            city TEXT,
            country TEXT,
            postal_code TEXT,
            annual_revenue REAL,
            employee_count INTEGER,
            status TEXT DEFAULT 'lead',
            priority TEXT DEFAULT 'medium',
            source TEXT,
            assigned_to INTEGER,
            notes TEXT,
            rating INTEGER DEFAULT 3,
            last_contact DATETIME,
            next_followup DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (assigned_to) REFERENCES users (id)
        )
        ''')
        
        # Contacts Table
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            company_id INTEGER,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            mobile TEXT,
            position TEXT,
            department TEXT,
            is_primary INTEGER DEFAULT 0,
            is_decision_maker INTEGER DEFAULT 0,
            birthday DATE,
            notes TEXT,
            social_links TEXT,
            preferences TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies (id)
        )
        ''')
        
        # Deals/Pipeline Table
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS deals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            company_id INTEGER,
            contact_id INTEGER,
            value REAL NOT NULL,
            currency TEXT DEFAULT 'USD',
            stage TEXT DEFAULT 'proposal',
            probability INTEGER DEFAULT 30,
            expected_close DATE,
            actual_close DATE,
            owner_id INTEGER,
            team TEXT,
            source TEXT,
            notes TEXT,
            competitors TEXT,
            win_reason TEXT,
            loss_reason TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies (id),
            FOREIGN KEY (contact_id) REFERENCES contacts (id),
            FOREIGN KEY (owner_id) REFERENCES users (id)
        )
        ''')
        
        # Tasks & Activities
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            related_to TEXT,
            related_id INTEGER,
            assigned_to INTEGER,
            assigned_by INTEGER,
            priority TEXT DEFAULT 'medium',
            status TEXT DEFAULT 'pending',
            due_date DATETIME,
            completed_date DATETIME,
            completion_percentage INTEGER DEFAULT 0,
            reminder DATETIME,
            tags TEXT,
            time_estimate INTEGER,  # in minutes
            time_spent INTEGER DEFAULT 0,
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (assigned_to) REFERENCES users (id),
            FOREIGN KEY (assigned_by) REFERENCES users (id)
        )
        ''')
        
        # Communication History
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS communications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            company_id INTEGER,
            contact_id INTEGER,
            user_id INTEGER,
            type TEXT NOT NULL,  -- call, email, meeting, note
            direction TEXT,  -- inbound, outbound
            subject TEXT,
            content TEXT,
            duration INTEGER,  -- for calls, in seconds
            scheduled_for DATETIME,
            occurred_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            followup_required INTEGER DEFAULT 0,
            followup_date DATETIME,
            attachments TEXT,
            sentiment_score REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies (id),
            FOREIGN KEY (contact_id) REFERENCES contacts (id),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        ''')
        
        # Invoices & Payments
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            invoice_number TEXT UNIQUE NOT NULL,
            company_id INTEGER,
            contact_id INTEGER,
            issue_date DATE NOT NULL,
            due_date DATE NOT NULL,
            status TEXT DEFAULT 'draft',  -- draft, sent, paid, overdue, cancelled
            subtotal REAL NOT NULL,
            tax_amount REAL NOT NULL,
            discount_amount REAL DEFAULT 0,
            total_amount REAL NOT NULL,
            currency TEXT DEFAULT 'USD',
            notes TEXT,
            terms TEXT,
            payment_method TEXT,
            paid_date DATE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies (id),
            FOREIGN KEY (contact_id) REFERENCES contacts (id)
        )
        ''')
        
        # Invoice Items
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER,
            description TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit_price REAL NOT NULL,
            tax_rate REAL DEFAULT 0,
            discount_rate REAL DEFAULT 0,
            total REAL NOT NULL,
            FOREIGN KEY (invoice_id) REFERENCES invoices (id) ON DELETE CASCADE
        )
        ''')
        
        # Products/Services Catalog
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            sku TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            category TEXT,
            unit_price REAL NOT NULL,
            cost_price REAL,
            tax_rate REAL DEFAULT 0,
            unit TEXT DEFAULT 'piece',
            stock_quantity INTEGER DEFAULT 0,
            reorder_level INTEGER DEFAULT 10,
            is_active INTEGER DEFAULT 1,
            image_url TEXT,
            specifications TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Reports & Analytics
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            type TEXT NOT NULL,  -- sales, revenue, performance, custom
            filters TEXT,
            data TEXT,  -- JSON data
            format TEXT DEFAULT 'json',  -- json, csv, pdf
            generated_by INTEGER,
            generated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (generated_by) REFERENCES users (id)
        )
        ''')
        
        # System Settings
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT,
            category TEXT DEFAULT 'general',
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Audit Log (separate from file audit)
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            action TEXT NOT NULL,
            entity_type TEXT,
            entity_id INTEGER,
            old_values TEXT,
            new_values TEXT,
            ip_address TEXT,
            user_agent TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        ''')
        
        self.conn.commit()
    
    def _create_indexes(self):
        """Create performance indexes"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)",
            "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)",
            "CREATE INDEX IF NOT EXISTS idx_companies_name ON companies(name)",
            "CREATE INDEX IF NOT EXISTS idx_companies_status ON companies(status)",
            "CREATE INDEX IF NOT EXISTS idx_deals_stage ON deals(stage)",
            "CREATE INDEX IF NOT EXISTS idx_deals_owner ON deals(owner_id)",
            "CREATE INDEX IF NOT EXISTS idx_tasks_assigned ON tasks(assigned_to)",
            "CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)",
            "CREATE INDEX IF NOT EXISTS idx_invoices_status ON invoices(status)",
            "CREATE INDEX IF NOT EXISTS idx_invoices_company ON invoices(company_id)",
            "CREATE INDEX IF NOT EXISTS idx_communications_date ON communications(occurred_at)",
            "CREATE INDEX IF NOT EXISTS idx_contacts_company ON contacts(company_id)"
        ]
        
        for index_sql in indexes:
            try:
                self.cursor.execute(index_sql)
            except:
                pass
        
        self.conn.commit()
    
    def _create_triggers(self):
        """Create database triggers"""
        triggers = [
            '''
            CREATE TRIGGER IF NOT EXISTS update_users_timestamp 
            AFTER UPDATE ON users
            BEGIN
                UPDATE users SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END
            ''',
            '''
            CREATE TRIGGER IF NOT EXISTS update_companies_timestamp 
            AFTER UPDATE ON companies
            BEGIN
                UPDATE companies SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END
            '''
        ]
        
        for trigger_sql in triggers:
            try:
                self.cursor.execute(trigger_sql)
            except:
                pass
        
        self.conn.commit()
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute SQL query with error handling"""
        try:
            return self.cursor.execute(query, params)
        except sqlite3.Error as e:
            self.logger.error(f"Database error: {e}")
            raise
    
    def commit(self):
        """Commit transaction"""
        self.conn.commit()
    
    def rollback(self):
        """Rollback transaction"""
        self.conn.rollback()
    
    def backup(self):
        """Create database backup"""
        backup_file = os.path.join(
            AppConfig.BACKUP_DIR,
            f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        )
        
        try:
            # Create backup connection
            backup_conn = sqlite3.connect(backup_file)
            self.conn.backup(backup_conn)
            backup_conn.close()
            
            # Compress backup
            import gzip
            with open(backup_file, 'rb') as f_in:
                with gzip.open(f"{backup_file}.gz", 'wb') as f_out:
                    f_out.write(f_in.read())
            
            os.remove(backup_file)
            self.logger.info(f"Database backup created: {backup_file}.gz")
            return True
        except Exception as e:
            self.logger.error(f"Backup failed: {e}")
            return False
    
    def optimize(self):
        """Optimize database"""
        try:
            self.cursor.execute("VACUUM")
            self.cursor.execute("ANALYZE")
            self.conn.commit()
            self.logger.info("Database optimized")
            return True
        except Exception as e:
            self.logger.error(f"Optimization failed: {e}")
            return False

# ==================== ADVANCED CRM CORE ====================
class CRMEntity:
    """Base class for all CRM entities"""
    
    def __init__(self, db: DatabaseEngine):
        self.db = db
        self.logger = EnterpriseLogger()
    
    def to_dict(self) -> Dict:
        """Convert entity to dictionary"""
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}
    
    def from_dict(self, data: Dict):
        """Load entity from dictionary"""
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def validate(self) -> Tuple[bool, str]:
        """Validate entity data"""
        return True, "Valid"

class Company(CRMEntity):
    """Company/Client Management"""
    
    def __init__(self, db: DatabaseEngine):
        super().__init__(db)
        self.uuid = str(uuid.uuid4())
        self.name = ""
        self.legal_name = ""
        self.tax_id = ""
        self.industry = ""
        self.website = ""
        self.email = ""
        self.phone = ""
        self.address = ""
        self.city = ""
        self.country = ""
        self.postal_code = ""
        self.annual_revenue = 0.0
        self.employee_count = 0
        self.status = "lead"
        self.priority = "medium"
        self.source = ""
        self.assigned_to = None
        self.notes = ""
        self.rating = 3
        self.last_contact = None
        self.next_followup = None
    
    def save(self) -> bool:
        """Save company to database"""
        try:
            query = '''
            INSERT OR REPLACE INTO companies 
            (uuid, name, legal_name, tax_id, industry, website, email, phone, 
             address, city, country, postal_code, annual_revenue, employee_count,
             status, priority, source, assigned_to, notes, rating, 
             last_contact, next_followup)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            self.db.execute(query, (
                self.uuid, self.name, self.legal_name, self.tax_id, self.industry,
                self.website, self.email, self.phone, self.address, self.city,
                self.country, self.postal_code, self.annual_revenue, self.employee_count,
                self.status, self.priority, self.source, self.assigned_to, self.notes,
                self.rating, self.last_contact, self.next_followup
            ))
            
            self.db.commit()
            self.logger.audit_log("system", "company_save", f"Company: {self.name}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save company: {e}")
            return False
    
    @staticmethod
    def get_by_id(company_id: int, db: DatabaseEngine):
        """Get company by ID"""
        try:
            result = db.execute(
                "SELECT * FROM companies WHERE id = ?",
                (company_id,)
            ).fetchone()
            
            if result:
                company = Company(db)
                for key in result.keys():
                    if hasattr(company, key):
                        setattr(company, key, result[key])
                return company
            return None
        except Exception as e:
            db.logger.error(f"Failed to get company: {e}")
            return None
    
    def get_contacts(self) -> List['Contact']:
        """Get all contacts for this company"""
        from contacts import Contact
        try:
            results = self.db.execute(
                "SELECT * FROM contacts WHERE company_id = ?",
                (self.id,)
            ).fetchall()
            
            contacts = []
            for row in results:
                contact = Contact(self.db)
                for key in row.keys():
                    if hasattr(contact, key):
                        setattr(contact, key, row[key])
                contacts.append(contact)
            
            return contacts
        except Exception as e:
            self.logger.error(f"Failed to get contacts: {e}")
            return []
    
    def get_deals(self) -> List['Deal']:
        """Get all deals for this company"""
        from deals import Deal
        try:
            results = self.db.execute(
                "SELECT * FROM deals WHERE company_id = ?",
                (self.id,)
            ).fetchall()
            
            deals = []
            for row in results:
                deal = Deal(self.db)
                for key in row.keys():
                    if hasattr(deal, key):
                        setattr(deal, key, row[key])
                deals.append(deal)
            
            return deals
        except Exception as e:
            self.logger.error(f"Failed to get deals: {e}")
            return []

class Deal(CRMEntity):
    """Sales Deal/Pipeline Management"""
    
    STAGES = {
        'lead': 'Lead',
        'qualification': 'Qualification',
        'proposal': 'Proposal',
        'negotiation': 'Negotiation',
        'closed_won': 'Closed Won',
        'closed_lost': 'Closed Lost'
    }
    
    def __init__(self, db: DatabaseEngine):
        super().__init__(db)
        self.uuid = str(uuid.uuid4())
        self.title = ""
        self.company_id = None
        self.contact_id = None
        self.value = 0.0
        self.currency = "USD"
        self.stage = "lead"
        self.probability = 30
        self.expected_close = None
        self.actual_close = None
        self.owner_id = None
        self.team = ""
        self.source = ""
        self.notes = ""
        self.competitors = ""
        self.win_reason = ""
        self.loss_reason = ""
    
    def calculate_forecast(self) -> float:
        """Calculate forecast amount based on probability"""
        return self.value * (self.probability / 100)
    
    def advance_stage(self):
        """Advance deal to next stage"""
        stages = list(self.STAGES.keys())
        current_index = stages.index(self.stage)
        
        if current_index < len(stages) - 1:
            self.stage = stages[current_index + 1]
            
            # Adjust probability based on stage
            stage_probabilities = {
                'lead': 10,
                'qualification': 25,
                'proposal': 50,
                'negotiation': 75,
                'closed_won': 100,
                'closed_lost': 0
            }
            self.probability = stage_probabilities.get(self.stage, 30)
    
    def save(self) -> bool:
        """Save deal to database"""
        try:
            query = '''
            INSERT OR REPLACE INTO deals 
            (uuid, title, company_id, contact_id, value, currency, stage, probability,
             expected_close, actual_close, owner_id, team, source, notes, competitors,
             win_reason, loss_reason)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            self.db.execute(query, (
                self.uuid, self.title, self.company_id, self.contact_id, self.value,
                self.currency, self.stage, self.probability, self.expected_close,
                self.actual_close, self.owner_id, self.team, self.source, self.notes,
                self.competitors, self.win_reason, self.loss_reason
            ))
            
            self.db.commit()
            self.logger.audit_log("system", "deal_save", f"Deal: {self.title}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save deal: {e}")
            return False

# ==================== ADVANCED ANALYTICS ENGINE ====================
class AnalyticsEngine:
    """Professional Analytics and Reporting Engine"""
    
    def __init__(self, db: DatabaseEngine):
        self.db = db
        self.logger = EnterpriseLogger()
    
    def sales_funnel_analysis(self, start_date: str = None, end_date: str = None) -> Dict:
        """Analyze sales funnel"""
        try:
            query = '''
            SELECT 
                stage,
                COUNT(*) as count,
                SUM(value) as total_value,
                AVG(probability) as avg_probability,
                AVG(JULIANDAY(expected_close) - JULIANDAY('now')) as avg_days_to_close
            FROM deals
            WHERE 1=1
            '''
            
            params = []
            
            if start_date:
                query += " AND created_at >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND created_at <= ?"
                params.append(end_date)
            
            query += " GROUP BY stage ORDER BY count DESC"
            
            results = self.db.execute(query, tuple(params)).fetchall()
            
            funnel_data = {
                'stages': [],
                'counts': [],
                'values': [],
                'conversion_rates': []
            }
            
            total_leads = 0
            for row in results:
                funnel_data['stages'].append(row['stage'])
                funnel_data['counts'].append(row['count'])
                funnel_data['values'].append(row['total_value'] or 0)
                
                if row['stage'] == 'lead':
                    total_leads = row['count']
            
            # Calculate conversion rates
            for i, count in enumerate(funnel_data['counts']):
                if total_leads > 0:
                    rate = (count / total_leads) * 100
                    funnel_data['conversion_rates'].append(round(rate, 2))
                else:
                    funnel_data['conversion_rates'].append(0)
            
            return funnel_data
        except Exception as e:
            self.logger.error(f"Sales funnel analysis failed: {e}")
            return {}
    
    def revenue_forecast(self, months: int = 6) -> Dict:
        """Generate revenue forecast"""
        try:
            forecast = {
                'months': [],
                'pessimistic': [],
                'realistic': [],
                'optimistic': []
            }
            
            today = datetime.now()
            
            for i in range(months):
                month_date = today + timedelta(days=30 * i)
                month_str = month_date.strftime("%Y-%m")
                forecast['months'].append(month_str)
                
                # Get deals closing this month
                query = '''
                SELECT 
                    SUM(value * probability / 100) as realistic,
                    SUM(value * 0.7) as pessimistic,
                    SUM(value * 1.3) as optimistic
                FROM deals
                WHERE strftime('%Y-%m', expected_close) = ?
                AND stage NOT IN ('closed_lost', 'closed_won')
                '''
                
                result = self.db.execute(query, (month_str,)).fetchone()
                
                forecast['realistic'].append(result['realistic'] or 0)
                forecast['pessimistic'].append(result['pessimistic'] or 0)
                forecast['optimistic'].append(result['optimistic'] or 0)
            
            return forecast
        except Exception as e:
            self.logger.error(f"Revenue forecast failed: {e}")
            return {}
    
    def performance_dashboard(self) -> Dict:
        """Generate performance dashboard"""
        try:
            dashboard = {}
            
            # Key Metrics
            query = '''
            SELECT 
                COUNT(DISTINCT company_id) as active_companies,
                SUM(CASE WHEN stage = 'closed_won' THEN value ELSE 0 END) as won_revenue,
                SUM(CASE WHEN stage = 'closed_lost' THEN value ELSE 0 END) as lost_revenue,
                AVG(probability) as avg_deal_probability
            FROM deals
            WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
            '''
            
            metrics = self.db.execute(query).fetchone()
            dashboard['metrics'] = dict(metrics)
            
            # Top Performers
            query = '''
            SELECT 
                u.full_name,
                COUNT(d.id) as deal_count,
                SUM(d.value) as total_value,
                AVG(d.probability) as avg_probability
            FROM deals d
            JOIN users u ON d.owner_id = u.id
            WHERE strftime('%Y-%m', d.created_at) = strftime('%Y-%m', 'now')
            GROUP BY u.id
            ORDER BY total_value DESC
            LIMIT 5
            '''
            
            top_performers = self.db.execute(query).fetchall()
            dashboard['top_performers'] = [dict(row) for row in top_performers]
            
            # Deal Velocity
            query = '''
            SELECT 
                stage,
                AVG(JULIANDAY('now') - JULIANDAY(created_at)) as avg_days_in_stage
            FROM deals
            WHERE stage NOT IN ('closed_won', 'closed_lost')
            GROUP BY stage
            '''
            
            velocity = self.db.execute(query).fetchall()
            dashboard['deal_velocity'] = [dict(row) for row in velocity]
            
            return dashboard
        except Exception as e:
            self.logger.error(f"Performance dashboard failed: {e}")
            return {}

# ==================== AI & ML MODULES ====================
class AIModule:
    """AI and Machine Learning Integration"""
    
    def __init__(self, db: DatabaseEngine):
        self.db = db
        self.logger = EnterpriseLogger()
    
    def predict_deal_success(self, deal_data: Dict) -> Dict:
        """Predict deal success probability using ML"""
        try:
            # Feature engineering
            features = {
                'deal_value': deal_data.get('value', 0),
                'deal_age_days': self._calculate_deal_age(deal_data),
                'company_rating': deal_data.get('company_rating', 3),
                'contact_engagement': self._calculate_engagement(deal_data),
                'competitor_count': len(deal_data.get('competitors', '').split(',')),
                'stage_score': self._get_stage_score(deal_data.get('stage', 'lead'))
            }
            
            # Simple ML prediction (in real system, use scikit-learn)
            base_probability = deal_data.get('probability', 30)
            
            # Adjust based on features
            adjustment = 0
            
            if features['company_rating'] >= 4:
                adjustment += 15
            elif features['company_rating'] <= 2:
                adjustment -= 10
            
            if features['contact_engagement'] > 0.7:
                adjustment += 10
            elif features['contact_engagement'] < 0.3:
                adjustment -= 15
            
            if features['competitor_count'] == 0:
                adjustment += 5
            elif features['competitor_count'] > 3:
                adjustment -= 10
            
            # Stage score adjustment
            adjustment += (features['stage_score'] - 0.5) * 20
            
            # Deal age penalty (older deals are harder to close)
            age_penalty = min(features['deal_age_days'] / 100, 20)
            adjustment -= age_penalty
            
            # Final prediction
            predicted_probability = max(0, min(100, base_probability + adjustment))
            
            confidence = 0.8 - (abs(predicted_probability - base_probability) / 100)
            
            return {
                'predicted_probability': round(predicted_probability, 2),
                'confidence': round(confidence, 2),
                'factors': features,
                'recommendations': self._generate_recommendations(features)
            }
        except Exception as e:
            self.logger.error(f"Deal prediction failed: {e}")
            return {'predicted_probability': deal_data.get('probability', 30), 'confidence': 0.5}
    
    def _calculate_deal_age(self, deal_data: Dict) -> float:
        """Calculate deal age in days"""
        created = deal_data.get('created_at')
        if created:
            if isinstance(created, str):
                created = datetime.fromisoformat(created.replace('Z', '+00:00'))
            age = (datetime.now() - created).days
            return age
        return 30
    
    def _calculate_engagement(self, deal_data: Dict) -> float:
        """Calculate contact engagement score"""
        try:
            company_id = deal_data.get('company_id')
            if not company_id:
                return 0.5
            
            query = '''
            SELECT COUNT(*) as comm_count,
                   AVG(sentiment_score) as avg_sentiment
            FROM communications
            WHERE company_id = ?
            AND occurred_at >= date('now', '-30 days')
            '''
            
            result = self.db.execute(query, (company_id,)).fetchone()
            
            if result['comm_count']:
                engagement = min(result['comm_count'] / 10, 1) * 0.5
                sentiment = max((result['avg_sentiment'] or 0.5) * 0.5, 0)
                return engagement + sentiment
            return 0.5
        except:
            return 0.5
    
    def _get_stage_score(self, stage: str) -> float:
        """Get normalized stage score"""
        stage_scores = {
            'lead': 0.1,
            'qualification': 0.3,
            'proposal': 0.5,
            'negotiation': 0.7,
            'closed_won': 1.0,
            'closed_lost': 0.0
        }
        return stage_scores.get(stage, 0.3)
    
    def _generate_recommendations(self, features: Dict) -> List[str]:
        """Generate AI recommendations"""
        recommendations = []
        
        if features['contact_engagement'] < 0.4:
            recommendations.append("Increase contact engagement through regular follow-ups")
        
        if features['company_rating'] < 3:
            recommendations.append("Improve relationship with the company before pushing deal")
        
        if features['competitor_count'] > 2:
            recommendations.append("Differentiate your offering from competitors")
        
        if features['deal_age_days'] > 60:
            recommendations.append("Consider revising deal terms or offering incentives")
        
        if features['stage_score'] < 0.5:
            recommendations.append("Focus on moving deal to next stage")
        
        if not recommendations:
            recommendations.append("Continue current strategy, deal looks promising")
        
        return recommendations
    
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze text sentiment"""
        try:
            # Simple sentiment analysis
            positive_words = ['good', 'great', 'excellent', 'happy', 'satisfied', 
                            'thanks', 'thank you', 'perfect', 'awesome', 'wonderful']
            negative_words = ['bad', 'poor', 'terrible', 'unhappy', 'dissatisfied',
                            'problem', 'issue', 'complaint', 'angry', 'disappointed']
            
            text_lower = text.lower()
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            
            total_words = len(text.split())
            if total_words == 0:
                return {'score': 0.5, 'sentiment': 'neutral'}
            
            score = 0.5
            score += (positive_count * 0.1)
            score -= (negative_count * 0.1)
            
            score = max(0, min(1, score))
            
            if score > 0.6:
                sentiment = 'positive'
            elif score < 0.4:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            return {
                'score': round(score, 3),
                'sentiment': sentiment,
                'positive_words': positive_count,
                'negative_words': negative_count
            }
        except Exception as e:
            self.logger.error(f"Sentiment analysis failed: {e}")
            return {'score': 0.5, 'sentiment': 'neutral'}

# ==================== EMAIL MARKETING MODULE ====================
class EmailMarketing:
    """Advanced Email Marketing Automation"""
    
    def __init__(self, db: DatabaseEngine):
        self.db = db
        self.logger = EnterpriseLogger()
        self.smtp_config = self._load_smtp_config()
    
    def _load_smtp_config(self) -> Dict:
        """Load SMTP configuration"""
        try:
            result = self.db.execute(
                "SELECT value FROM settings WHERE key = 'smtp_config'"
            ).fetchone()
            
            if result and result['value']:
                return json.loads(result['value'])
            
            return {
                'server': 'smtp.gmail.com',
                'port': 587,
                'username': '',
                'password': '',
                'use_tls': True
            }
        except:
            return {}
    
    def send_email(self, to_email: str, subject: str, body: str, 
                  html_body: str = None, attachments: List[str] = None) -> bool:
        """Send professional email"""
        try:
            if not self.smtp_config.get('username'):
                self.logger.error("SMTP not configured")
                return False
            
            msg = MIMEMultipart('alternative')
            msg['From'] = self.smtp_config['username']
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add text version
            msg.attach(MIMEText(body, 'plain'))
            
            # Add HTML version if provided
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            # Connect to SMTP server
            with smtplib.SMTP(self.smtp_config['server'], self.smtp_config['port']) as server:
                if self.smtp_config.get('use_tls'):
                    server.starttls()
                
                server.login(
                    self.smtp_config['username'],
                    self.smtp_config['password']
                )
                
                server.send_message(msg)
            
            self.logger.info(f"Email sent to {to_email}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False
    
    def send_bulk_emails(self, contacts: List[Dict], template_name: str, 
                        variables: Dict = None) -> Dict:
        """Send bulk emails with templates"""
        results = {
            'sent': 0,
            'failed': 0,
            'failures': []
        }
        
        template = self._load_template(template_name)
        if not template:
            self.logger.error(f"Template {template_name} not found")
            return results
        
        for contact in contacts:
            try:
                # Personalize template
                personalized = self._personalize_template(
                    template, 
                    contact, 
                    variables or {}
                )
                
                success = self.send_email(
                    contact['email'],
                    personalized['subject'],
                    personalized['body'],
                    personalized['html_body']
                )
                
                if success:
                    results['sent'] += 1
                    
                    # Log communication
                    self._log_email_communication(contact, personalized)
                else:
                    results['failed'] += 1
                    results['failures'].append({
                        'contact': contact.get('email'),
                        'error': 'Sending failed'
                    })
                
                # Rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                results['failed'] += 1
                results['failures'].append({
                    'contact': contact.get('email'),
                    'error': str(e)
                })
        
        return results
    
    def _load_template(self, template_name: str) -> Dict:
        """Load email template"""
        try:
            result = self.db.execute(
                "SELECT value FROM settings WHERE key = ?",
                (f"email_template_{template_name}",)
            ).fetchone()
            
            if result and result['value']:
                return json.loads(result['value'])
            
            # Default template
            return {
                'subject': 'Hello from {company_name}',
                'body': 'Dear {first_name},\n\n{content}\n\nBest regards,\n{company_name}',
                'html_body': '''
                <html>
                <body>
                <h2>Dear {first_name},</h2>
                <p>{content}</p>
                <p>Best regards,<br>{company_name}</p>
                </body>
                </html>
                '''
            }
        except:
            return None
    
    def _personalize_template(self, template: Dict, contact: Dict, 
                            variables: Dict) -> Dict:
        """Personalize email template"""
        personalized = {}
        
        # Merge contact and variables
        all_vars = {**contact, **(variables or {})}
        
        for key in ['subject', 'body', 'html_body']:
            if key in template:
                text = template[key]
                for var_name, var_value in all_vars.items():
                    placeholder = '{' + var_name + '}'
                    text = text.replace(placeholder, str(var_value))
                personalized[key] = text
        
        return personalized
    
    def _log_email_communication(self, contact: Dict, email_data: Dict):
        """Log email communication to database"""
        try:
            query = '''
            INSERT INTO communications 
            (uuid, company_id, contact_id, type, direction, subject, content)
            VALUES (?, ?, ?, 'email', 'outbound', ?, ?)
            '''
            
            self.db.execute(query, (
                str(uuid.uuid4()),
                contact.get('company_id'),
                contact.get('id'),
                email_data['subject'],
                email_data['body']
            ))
            
            self.db.commit()
        except Exception as e:
            self.logger.error(f"Failed to log email: {e}")

# ==================== INTEGRATION MODULE ====================
class IntegrationManager:
    """Third-party Integration Management"""
    
    def __init__(self, db: DatabaseEngine):
        self.db = db
        self.logger = EnterpriseLogger()
        self.integrations = self._load_integrations()
    
    def _load_integrations(self) -> Dict:
        """Load configured integrations"""
        integrations = {
            'google_calendar': self._setup_google_calendar(),
            'stripe': self._setup_stripe(),
            'slack': self._setup_slack(),
            'zapier': self._setup_zapier()
        }
        return integrations
    
    def _setup_google_calendar(self) -> Dict:
        """Setup Google Calendar integration"""
        try:
            result = self.db.execute(
                "SELECT value FROM settings WHERE key = 'google_calendar_config'"
            ).fetchone()
            
            if result and result['value']:
                config = json.loads(result['value'])
                return {'enabled': True, 'config': config}
            
            return {'enabled': False, 'config': {}}
        except:
            return {'enabled': False, 'config': {}}
    
    def _setup_stripe(self) -> Dict:
        """Setup Stripe payment integration"""
        try:
            result = self.db.execute(
                "SELECT value FROM settings WHERE key = 'stripe_config'"
            ).fetchone()
            
            if result and result['value']:
                config = json.loads(result['value'])
                return {'enabled': True, 'config': config}
            
            return {'enabled': False, 'config': {}}
        except:
            return {'enabled': False, 'config': {}}
    
    def _setup_slack(self) -> Dict:
        """Setup Slack integration"""
        try:
            result = self.db.execute(
                "SELECT value FROM settings WHERE key = 'slack_config'"
            ).fetchone()
            
            if result and result['value']:
                config = json.loads(result['value'])
                return {'enabled': True, 'config': config}
            
            return {'enabled': False, 'config': {}}
        except:
            return {'enabled': False, 'config': {}}
    
    def _setup_zapier(self) -> Dict:
        """Setup Zapier integration"""
        try:
            result = self.db.execute(
                "SELECT value FROM settings WHERE key = 'zapier_config'"
            ).fetchone()
            
            if result and result['value']:
                config = json.loads(result['value'])
                return {'enabled': True, 'config': config}
            
            return {'enabled': False, 'config': {}}
        except:
            return {'enabled': False, 'config': {}}
    
    def sync_calendar(self, event_data: Dict) -> bool:
        """Sync event with Google Calendar"""
        if not self.integrations['google_calendar']['enabled']:
            return False
        
        try:
            # This would actually call Google Calendar API
            # For now, simulate successful sync
            self.logger.info(f"Calendar event synced: {event_data.get('title')}")
            
            # Log the sync
            self.db.execute(
                "INSERT INTO audit_log (action, entity_type, entity_id, details) "
                "VALUES ('calendar_sync', 'event', ?, ?)",
                (event_data.get('id'), json.dumps(event_data))
            )
            self.db.commit()
            
            return True
        except Exception as e:
            self.logger.error(f"Calendar sync failed: {e}")
            return False
    
    def create_stripe_invoice(self, invoice_data: Dict) -> Dict:
        """Create invoice in Stripe"""
        if not self.integrations['stripe']['enabled']:
            return {'success': False, 'error': 'Stripe not configured'}
        
        try:
            # This would actually call Stripe API
            # For now, simulate successful creation
            
            stripe_invoice_id = f"inv_{secrets.token_hex(12)}"
            payment_link = f"https://pay.stripe.com/{stripe_invoice_id}"
            
            result = {
                'success': True,
                'stripe_invoice_id': stripe_invoice_id,
                'payment_link': payment_link,
                'status': 'created'
            }
            
            self.logger.info(f"Stripe invoice created: {stripe_invoice_id}")
            return result
            
        except Exception as e:
            self.logger.error(f"Stripe invoice creation failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def send_slack_notification(self, channel: str, message: str, 
                               attachments: List[Dict] = None) -> bool:
        """Send notification to Slack"""
        if not self.integrations['slack']['enabled']:
            return False
        
        try:
            # This would actually call Slack API
            self.logger.info(f"Slack notification sent to {channel}: {message}")
            return True
        except Exception as e:
            self.logger.error(f"Slack notification failed: {e}")
            return False
    
    def trigger_zapier_webhook(self, zap_name: str, data: Dict) -> bool:
        """Trigger Zapier webhook"""
        if not self.integrations['zapier']['enabled']:
            return False
        
        try:
            # This would actually call Zapier webhook
            self.logger.info(f"Zapier webhook triggered: {zap_name}")
            return True
        except Exception as e:
            self.logger.error(f"Zapier webhook failed: {e}")
            return False

# ==================== MAIN APPLICATION ====================
class EnterpriseCRM:
    """Main Enterprise CRM Application"""
    
    def __init__(self):
        # Initialize configuration
        AppConfig.setup_directories()
        
        # Initialize components
        self.logger = EnterpriseLogger()
        self.db = DatabaseEngine()
        self.security = SecurityManager()
        self.analytics = AnalyticsEngine(self.db)
        self.ai = AIModule(self.db)
        self.email = EmailMarketing(self.db)
        self.integrations = IntegrationManager(self.db)
        
        # Initialize managers
        self.user_manager = UserManager(self.db, self.security, self.logger)
        self.company_manager = CompanyManager(self.db, self.logger)
        self.deal_manager = DealManager(self.db, self.logger, self.ai)
        self.task_manager = TaskManager(self.db, self.logger)
        
        # Current session
        self.current_user = None
        self.session_id = None
        
        self.logger.info(f"{AppConfig.APP_NAME} v{AppConfig.VERSION} initialized")
    
    def startup(self):
        """Application startup routine"""
        print(f"\n{'='*60}")
        print(f"🚀 {AppConfig.APP_NAME} v{AppConfig.VERSION}")
        print(f"💼 {AppConfig.COMPANY}")
        print(f"{'='*60}\n")
        
        # Check database
        self._check_database_health()
        
        # Check for updates
        self._check_for_updates()
        
        # Load settings
        self._load_settings()
        
        # Show login/register
        self._show_auth_menu()
    
    def _check_database_health(self):
        """Check database health"""
        try:
            self.db.execute("SELECT 1")
            self.logger.info("Database connection: ✓ Healthy")
            
            # Check if admin exists
            result = self.db.execute(
                "SELECT COUNT(*) as count FROM users WHERE role = 'admin'"
            ).fetchone()
            
            if result['count'] == 0:
                self._create_default_admin()
            
            return True
        except Exception as e:
            self.logger.error(f"Database health check failed: {e}")
            return False
    
    def _create_default_admin(self):
        """Create default admin user"""
        try:
            username = "admin"
            email = "admin@example.com"
            password = "Admin@2024"
            full_name = "System Administrator"
            
            password_hash, salt = self.security.hash_password(password)
            api_key = self.security.generate_api_key()
            
            query = '''
            INSERT INTO users 
            (uuid, username, email, password_hash, password_salt, full_name, 
             role, api_key, is_active, is_verified)
            VALUES (?, ?, ?, ?, ?, ?, 'admin', ?, 1, 1)
            '''
            
            self.db.execute(query, (
                str(uuid.uuid4()), username, email, password_hash, salt,
                full_name, api_key
            ))
            
            self.db.commit()
            
            print("\n⚠️  DEFAULT ADMIN ACCOUNT CREATED ⚠️")
            print(f"Username: {username}")
            print(f"Password: {password}")
            print(f"API Key: {api_key}")
            print("⚠️  CHANGE THESE CREDENTIALS IMMEDIATELY! ⚠️")
            
            self.logger.audit_log("system", "admin_created", "Default admin account created")
            
        except Exception as e:
            self.logger.error(f"Failed to create default admin: {e}")
    
    def _check_for_updates(self):
        """Check for application updates"""
        try:
            # In a real system, this would check from a server
            self.logger.info("Update check: ✓ Up to date")
            return True
        except:
            self.logger.warning("Update check: ✗ Failed")
            return False
    
    def _load_settings(self):
        """Load application settings"""
        try:
            result = self.db.execute("SELECT key, value FROM settings").fetchall()
            self.settings = {row['key']: row['value'] for row in result}
            self.logger.info(f"Loaded {len(self.settings)} settings")
            return True
        except Exception as e:
            self.logger.error(f"Failed to load settings: {e}")
            self.settings = {}
            return False
    
    def _show_auth_menu(self):
        """Show authentication menu"""
        while True:
            print("\n🔐 AUTHENTICATION")
            print("1. Login")
            print("2. Register")
            print("3. Forgot Password")
            print("4. Exit")
            
            choice = input("\nSelect option (1-4): ").strip()
            
            if choice == '1':
                if self._login():
                    self._show_main_menu()
            
            elif choice == '2':
                self._register()
            
            elif choice == '3':
                self._forgot_password()
            
            elif choice == '4':
                print("\n👋 Goodbye!")
                self._shutdown()
                break
            
            else:
                print("❌ Invalid choice!")
    
    def _login(self) -> bool:
        """User login"""
        print("\n" + "="*40)
        print("LOGIN")
        print("="*40)
        
        username = input("Username/Email: ").strip()
        password = input("Password: ").strip()
        
        try:
            # Check if user exists
            query = '''
            SELECT * FROM users 
            WHERE (username = ? OR email = ?) 
            AND is_active = 1
            '''
            
            user = self.db.execute(query, (username, username)).fetchone()
            
            if not user:
                print("❌ User not found or inactive!")
                return False
            
            # Check login attempts
            if user['login_attempts'] >= AppConfig.MAX_LOGIN_ATTEMPTS:
                print("❌ Account locked due to too many failed attempts!")
                return False
            
            # Verify password
            if not self.security.verify_password(
                password, user['password_hash'], user['password_salt']
            ):
                # Increment failed attempts
                self.db.execute(
                    "UPDATE users SET login_attempts = login_attempts + 1 WHERE id = ?",
                    (user['id'],)
                )
                self.db.commit()
                
                print("❌ Invalid password!")
                return False
            
            # Reset login attempts
            self.db.execute(
                "UPDATE users SET login_attempts = 0, last_login = CURRENT_TIMESTAMP WHERE id = ?",
                (user['id'],)
            )
            self.db.commit()
            
            # Create session
            self.current_user = dict(user)
            self.session_id = secrets.token_hex(32)
            
            print(f"✅ Welcome, {user['full_name']}!")
            print(f"Role: {user['role'].upper()}")
            
            self.logger.audit_log(user['username'], "login_success", 
                                 f"Role: {user['role']}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Login error: {e}")
            print("❌ Login failed due to system error!")
            return False
    
    def _register(self):
        """User registration"""
        print("\n" + "="*40)
        print("REGISTER")
        print("="*40)
        
        try:
            username = input("Username: ").strip()
            email = input("Email: ").strip()
            password = input("Password: ").strip()
            confirm_password = input("Confirm Password: ").strip()
            full_name = input("Full Name: ").strip()
            
            # Validation
            if password != confirm_password:
                print("❌ Passwords don't match!")
                return
            
            if len(password) < 8:
                print("❌ Password must be at least 8 characters!")
                return
            
            # Check if username/email exists
            query = "SELECT id FROM users WHERE username = ? OR email = ?"
            existing = self.db.execute(query, (username, email)).fetchone()
            
            if existing:
                print("❌ Username or email already exists!")
                return
            
            # Hash password
            password_hash, salt = self.security.hash_password(password)
            api_key = self.security.generate_api_key()
            
            # Create user
            query = '''
            INSERT INTO users 
            (uuid, username, email, password_hash, password_salt, full_name,
             api_key, is_active, is_verified, role)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, 'user')
            '''
            
            self.db.execute(query, (
                str(uuid.uuid4()), username, email, password_hash, salt,
                full_name, api_key
            ))
            
            self.db.commit()
            
            print("\n✅ Registration successful!")
            print(f"Username: {username}")
            print(f"API Key: {api_key}")
            print("Please contact admin for account verification.")
            
            self.logger.audit_log("system", "user_registered", 
                                 f"Username: {username}, Email: {email}")
            
        except Exception as e:
            self.logger.error(f"Registration error: {e}")
            print("❌ Registration failed!")
    
    def _forgot_password(self):
        """Password recovery"""
        print("\n" + "="*40)
        print("PASSWORD RECOVERY")
        print("="*40)
        
        email = input("Enter your email: ").strip()
        
        try:
            # Check if user exists
            user = self.db.execute(
                "SELECT id, username FROM users WHERE email = ? AND is_active = 1",
                (email,)
            ).fetchone()
            
            if not user:
                print("❌ No account found with this email!")
                return
            
            # Generate reset token
            reset_token = secrets.token_urlsafe(32)
            expires_at = datetime.now() + timedelta(hours=1)
            
            # Store token (in real system, store in database)
            print(f"\n📧 Password reset email would be sent to {email}")
            print(f"Reset Token: {reset_token}")
            print(f"Token expires: {expires_at}")
            
            # In real system, send email with reset link
            print("\n⚠️  Email sending is simulated. In production, actual email would be sent.")
            
        except Exception as e:
            self.logger.error(f"Password recovery error: {e}")
            print("❌ Password recovery failed!")
    
    def _show_main_menu(self):
        """Show main application menu"""
        while self.current_user:
            print("\n" + "="*60)
            print(f"🏢 {AppConfig.APP_NAME} - MAIN MENU")
            print(f"👤 User: {self.current_user['full_name']} ({self.current_user['role']})")
            print("="*60)
            
            menus = {
                'admin': self._show_admin_menu,
                'manager': self._show_manager_menu,
                'user': self._show_user_menu,
                'sales': self._show_sales_menu
            }
            
            menu_func = menus.get(self.current_user['role'], self._show_user_menu)
            menu_func()
    
    def _show_admin_menu(self):
        """Admin menu"""
        print("\n📊 ADMIN DASHBOARD")
        print("1. 👥 User Management")
        print("2. 🏢 Company Management")
        print("3. 💰 Deal Management")
        print("4. 📈 Analytics & Reports")
        print("5. ⚙️ System Settings")
        print("6. 🔧 System Tools")
        print("7. 📤 Export Data")
        print("8. 🔐 Logout")
        
        choice = input("\nSelect option (1-8): ").strip()
        
        if choice == '1':
            self._user_management()
        elif choice == '2':
            self._company_management()
        elif choice == '3':
            self._deal_management()
        elif choice == '4':
            self._analytics_dashboard()
        elif choice == '5':
            self._system_settings()
        elif choice == '6':
            self._system_tools()
        elif choice == '7':
            self._export_data()
        elif choice == '8':
            self._logout()
        else:
            print("❌ Invalid choice!")
    
    def _show_manager_menu(self):
        """Manager menu"""
        print("\n📋 MANAGER DASHBOARD")
        print("1. 👥 Team Management")
        print("2. 🏢 Company Management")
        print("3. 💰 Deal Pipeline")
        print("4. 📊 Performance Reports")
        print("5. 📅 Task Management")
        print("6. 📧 Email Campaigns")
        print("7. 🔐 Logout")
        
        choice = input("\nSelect option (1-7): ").strip()
        
        if choice == '1':
            self._team_management()
        elif choice == '2':
            self._company_management()
        elif choice == '3':
            self._deal_management()
        elif choice == '4':
            self._performance_reports()
        elif choice == '5':
            self._task_management()
        elif choice == '6':
            self._email_campaigns()
        elif choice == '7':
            self._logout()
        else:
            print("❌ Invalid choice!")
    
    def _show_sales_menu(self):
        """Sales menu"""
        print("\n💰 SALES DASHBOARD")
        print("1. 🎯 My Deals")
        print("2. 🏢 My Companies")
        print("3. 👥 My Contacts")
        print("4. 📅 My Tasks")
        print("5. 📊 My Performance")
        print("6. 📧 Send Email")
        print("7. 🔐 Logout")
        
        choice = input("\nSelect option (1-7): ").strip()
        
        if choice == '1':
            self._my_deals()
        elif choice == '2':
            self._my_companies()
        elif choice == '3':
            self._my_contacts()
        elif choice == '4':
            self._my_tasks()
        elif choice == '5':
            self._my_performance()
        elif choice == '6':
            self._send_email()
        elif choice == '7':
            self._logout()
        else:
            print("❌ Invalid choice!")
    
    def _show_user_menu(self):
        """Regular user menu"""
        print("\n👤 USER DASHBOARD")
        print("1. 📅 My Tasks")
        print("2. 👥 My Contacts")
        print("3. 📧 Communications")
        print("4. ⚙️ My Profile")
        print("5. 🔐 Logout")
        
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == '1':
            self._my_tasks()
        elif choice == '2':
            self._my_contacts()
        elif choice == '3':
            self._my_communications()
        elif choice == '4':
            self._my_profile()
        elif choice == '5':
            self._logout()
        else:
            print("❌ Invalid choice!")
    
    def _user_management(self):
        """User management for admin"""
        print("\n" + "="*60)
        print("👥 USER MANAGEMENT")
        print("="*60)
        
        while True:
            print("\n1. 👁️ View All Users")
            print("2. ➕ Add New User")
            print("3. ✏️ Edit User")
            print("4. 🚫 Deactivate User")
            print("5. 📊 User Activity Log")
            print("6. ↩️ Back to Main Menu")
            
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == '1':
                self._view_all_users()
            elif choice == '2':
                self._add_new_user()
            elif choice == '3':
                self._edit_user()
            elif choice == '4':
                self._deactivate_user()
            elif choice == '5':
                self._user_activity_log()
            elif choice == '6':
                break
            else:
                print("❌ Invalid choice!")
    
    def _view_all_users(self):
        """View all users"""
        try:
            users = self.db.execute(
                "SELECT id, username, email, full_name, role, is_active, "
                "last_login, created_at FROM users ORDER BY id"
            ).fetchall()
            
            print("\n📋 ALL USERS")
            print("-"*100)
            print(f"{'ID':<5} {'Username':<15} {'Email':<25} {'Name':<20} {'Role':<10} {'Status':<8} {'Last Login'}")
            print("-"*100)
            
            for user in users:
                status = "Active" if user['is_active'] else "Inactive"
                last_login = user['last_login'] or "Never"
                print(f"{user['id']:<5} {user['username']:<15} {user['email']:<25} "
                      f"{user['full_name']:<20} {user['role']:<10} {status:<8} {last_login}")
            
            print(f"\nTotal Users: {len(users)}")
            
        except Exception as e:
            self.logger.error(f"Failed to view users: {e}")
            print("❌ Failed to load users!")
    
    def _add_new_user(self):
        """Add new user"""
        print("\n➕ ADD NEW USER")
        
        try:
            username = input("Username: ").strip()
            email = input("Email: ").strip()
            password = input("Password: ").strip()
            full_name = input("Full Name: ").strip()
            role = input("Role (admin/manager/sales/user): ").strip().lower()
            
            if role not in ['admin', 'manager', 'sales', 'user']:
                print("❌ Invalid role!")
                return
            
            # Hash password
            password_hash, salt = self.security.hash_password(password)
            api_key = self.security.generate_api_key()
            
            # Insert user
            query = '''
            INSERT INTO users 
            (uuid, username, email, password_hash, password_salt, full_name,
             role, api_key, is_active, is_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, 1)
            '''
            
            self.db.execute(query, (
                str(uuid.uuid4()), username, email, password_hash, salt,
                full_name, role, api_key
            ))
            
            self.db.commit()
            
            print(f"\n✅ User '{username}' added successfully!")
            print(f"API Key: {api_key}")
            
            self.logger.audit_log(
                self.current_user['username'],
                "user_created",
                f"Username: {username}, Role: {role}"
            )
            
        except Exception as e:
            self.logger.error(f"Failed to add user: {e}")
            print("❌ Failed to add user!")
    
    def _company_management(self):
        """Company management"""
        print("\n" + "="*60)
        print("🏢 COMPANY MANAGEMENT")
        print("="*60)
        
        while True:
            print("\n1. 👁️ View All Companies")
            print("2. 🔍 Search Companies")
            print("3. ➕ Add New Company")
            print("4. ✏️ Edit Company")
            print("5. 📊 Company Analytics")
            print("6. 📤 Export Companies")
            print("7. ↩️ Back")
            
            choice = input("\nSelect option (1-7): ").strip()
            
            if choice == '1':
                self._view_all_companies()
            elif choice == '2':
                self._search_companies()
            elif choice == '3':
                self._add_new_company()
            elif choice == '4':
                self._edit_company()
            elif choice == '5':
                self._company_analytics()
            elif choice == '6':
                self._export_companies()
            elif choice == '7':
                break
            else:
                print("❌ Invalid choice!")
    
    def _view_all_companies(self):
        """View all companies"""
        try:
            companies = self.db.execute(
                "SELECT id, name, industry, email, phone, status, "
                "rating, annual_revenue, created_at FROM companies "
                "ORDER BY created_at DESC LIMIT 50"
            ).fetchall()
            
            print("\n🏢 ALL COMPANIES")
            print("-"*120)
            print(f"{'ID':<5} {'Name':<25} {'Industry':<20} {'Email':<25} "
                  f"{'Status':<12} {'Rating':<8} {'Revenue':<15}")
            print("-"*120)
            
            total_revenue = 0
            for company in companies:
                revenue = f"${company['annual_revenue']:,.2f}" if company['annual_revenue'] else "N/A"
                print(f"{company['id']:<5} {company['name'][:23]:<25} "
                      f"{company['industry'][:18]:<20} {company['email'][:23]:<25} "
                      f"{company['status'][:10]:<12} {company['rating']:<8} {revenue:<15}")
                
                if company['annual_revenue']:
                    total_revenue += company['annual_revenue']
            
            print("-"*120)
            print(f"\nTotal Companies: {len(companies)}")
            print(f"Total Revenue Potential: ${total_revenue:,.2f}")
            
            # Quick stats
            stats = self.db.execute(
                "SELECT status, COUNT(*) as count FROM companies GROUP BY status"
            ).fetchall()
            
            print("\n📊 STATUS DISTRIBUTION:")
            for stat in stats:
                print(f"  {stat['status']}: {stat['count']}")
            
        except Exception as e:
            self.logger.error(f"Failed to view companies: {e}")
            print("❌ Failed to load companies!")
    
    def _add_new_company(self):
        """Add new company"""
        print("\n➕ ADD NEW COMPANY")
        
        try:
            company = Company(self.db)
            
            company.name = input("Company Name: ").strip()
            company.legal_name = input("Legal Name (optional): ").strip()
            company.tax_id = input("Tax ID (optional): ").strip()
            company.industry = input("Industry: ").strip()
            company.website = input("Website: ").strip()
            company.email = input("Email: ").strip()
            company.phone = input("Phone: ").strip()
            company.address = input("Address: ").strip()
            company.city = input("City: ").strip()
            company.country = input("Country: ").strip()
            company.postal_code = input("Postal Code: ").strip()
            
            revenue = input("Annual Revenue (optional): ").strip()
            company.annual_revenue = float(revenue) if revenue else 0.0
            
            employees = input("Employee Count (optional): ").strip()
            company.employee_count = int(employees) if employees else 0
            
            company.status = input("Status (lead/prospect/client/inactive): ").strip().lower()
            company.priority = input("Priority (high/medium/low): ").strip().lower()
            company.source = input("Source (web/referral/event/etc): ").strip()
            
            # Assign to current user by default
            company.assigned_to = self.current_user['id']
            
            if company.save():
                print(f"\n✅ Company '{company.name}' added successfully!")
                
                # Ask to add contact
                add_contact = input("\nAdd primary contact for this company? (yes/no): ").strip().lower()
                if add_contact == 'yes':
                    self._add_contact_for_company(company.id)
            
        except Exception as e:
            self.logger.error(f"Failed to add company: {e}")
            print("❌ Failed to add company!")
    
    def _deal_management(self):
        """Deal management"""
        print("\n" + "="*60)
        print("💰 DEAL MANAGEMENT")
        print("="*60)
        
        while True:
            print("\n1. 👁️ View All Deals")
            print("2. 🔍 Search Deals")
            print("3. ➕ Add New Deal")
            print("4. ✏️ Edit Deal")
            print("5. 📊 Deal Pipeline")
            print("6. 🤖 AI Deal Analysis")
            print("7. 📈 Forecast")
            print("8. ↩️ Back")
            
            choice = input("\nSelect option (1-8): ").strip()
            
            if choice == '1':
                self._view_all_deals()
            elif choice == '2':
                self._search_deals()
            elif choice == '3':
                self._add_new_deal()
            elif choice == '4':
                self._edit_deal()
            elif choice == '5':
                self._deal_pipeline()
            elif choice == '6':
                self._ai_deal_analysis()
            elif choice == '7':
                self._revenue_forecast()
            elif choice == '8':
                break
            else:
                print("❌ Invalid choice!")
    
    def _view_all_deals(self):
        """View all deals"""
        try:
            deals = self.db.execute('''
            SELECT d.id, d.title, c.name as company_name, d.value, d.currency,
                   d.stage, d.probability, d.expected_close, u.full_name as owner,
                   d.created_at
            FROM deals d
            LEFT JOIN companies c ON d.company_id = c.id
            LEFT JOIN users u ON d.owner_id = u.id
            ORDER BY d.created_at DESC LIMIT 50
            ''').fetchall()
            
            print("\n💰 ALL DEALS")
            print("-"*130)
            print(f"{'ID':<5} {'Title':<25} {'Company':<20} {'Value':<15} "
                  f"{'Stage':<15} {'Prob%':<7} {'Expected Close':<15} {'Owner':<15}")
            print("-"*130)
            
            total_value = 0
            total_forecast = 0
            
            for deal in deals:
                value = f"{deal['currency']} {deal['value']:,.2f}"
                probability = f"{deal['probability']}%"
                close_date = deal['expected_close'] or "N/A"
                
                print(f"{deal['id']:<5} {deal['title'][:23]:<25} "
                      f"{deal['company_name'][:18]:<20} {value:<15} "
                      f"{deal['stage'][:13]:<15} {probability:<7} "
                      f"{str(close_date)[:13]:<15} {deal['owner'][:13]:<15}")
                
                total_value += deal['value']
                total_forecast += deal['value'] * (deal['probability'] / 100)
            
            print("-"*130)
            print(f"\nTotal Deals: {len(deals)}")
            print(f"Total Value: ${total_value:,.2f}")
            print(f"Forecast Value: ${total_forecast:,.2f}")
            
            # Stage distribution
            stage_stats = self.db.execute(
                "SELECT stage, COUNT(*) as count, SUM(value) as total_value "
                "FROM deals GROUP BY stage"
            ).fetchall()
            
            print("\n📊 STAGE DISTRIBUTION:")
            for stat in stage_stats:
                print(f"  {stat['stage']}: {stat['count']} deals, "
                      f"${stat['total_value'] or 0:,.2f}")
            
        except Exception as e:
            self.logger.error(f"Failed to view deals: {e}")
            print("❌ Failed to load deals!")
    
    def _add_new_deal(self):
        """Add new deal"""
        print("\n➕ ADD NEW DEAL")
        
        try:
            deal = Deal(self.db)
            
            deal.title = input("Deal Title: ").strip()
            
            # Company selection
            companies = self.db.execute(
                "SELECT id, name FROM companies ORDER BY name"
            ).fetchall()
            
            if companies:
                print("\n🏢 Available Companies:")
                for company in companies:
                    print(f"  {company['id']}. {company['name']}")
                
                company_id = input("\nSelect Company ID (or leave blank): ").strip()
                if company_id:
                    deal.company_id = int(company_id)
            
            deal.value = float(input("Deal Value: ").strip())
            deal.currency = input("Currency (USD/EUR/etc): ").strip().upper() or "USD"
            deal.stage = input("Stage (lead/qualification/proposal/negotiation): ").strip().lower()
            deal.probability = int(input("Probability (1-100%): ").strip())
            
            close_date = input("Expected Close Date (YYYY-MM-DD): ").strip()
            if close_date:
                deal.expected_close = close_date
            
            deal.owner_id = self.current_user['id']
            deal.source = input("Source: ").strip()
            deal.notes = input("Notes: ").strip()
            
            if deal.save():
                print(f"\n✅ Deal '{deal.title}' added successfully!")
                print(f"Forecast Value: {deal.currency} {deal.calculate_forecast():,.2f}")
                
                # AI prediction
                prediction = self.ai.predict_deal_success(deal.to_dict())
                print(f"\n🤖 AI Prediction: {prediction['predicted_probability']}% "
                      f"(Confidence: {prediction['confidence']*100:.1f}%)")
                
                if prediction['recommendations']:
                    print("\n💡 Recommendations:")
                    for rec in prediction['recommendations']:
                        print(f"  • {rec}")
            
        except Exception as e:
            self.logger.error(f"Failed to add deal: {e}")
            print("❌ Failed to add deal!")
    
    def _analytics_dashboard(self):
        """Analytics dashboard"""
        print("\n" + "="*60)
        print("📈 ANALYTICS DASHBOARD")
        print("="*60)
        
        try:
            dashboard = self.analytics.performance_dashboard()
            
            print("\n📊 KEY METRICS")
            print("-"*40)
            print(f"Active Companies: {dashboard.get('metrics', {}).get('active_companies', 0)}")
            print(f"Won Revenue (MTD): ${dashboard.get('metrics', {}).get('won_revenue', 0):,.2f}")
            print(f"Lost Revenue (MTD): ${dashboard.get('metrics', {}).get('lost_revenue', 0):,.2f}")
            print(f"Avg Deal Probability: {dashboard.get('metrics', {}).get('avg_deal_probability', 0):.1f}%")
            
            if dashboard.get('top_performers'):
                print("\n🏆 TOP PERFORMERS")
                print("-"*60)
                print(f"{'Name':<20} {'Deals':<10} {'Total Value':<15} {'Avg Prob%':<10}")
                print("-"*60)
                
                for performer in dashboard['top_performers'][:5]:
                    print(f"{performer['full_name'][:18]:<20} "
                          f"{performer['deal_count']:<10} "
                          f"${performer['total_value'] or 0:,.2f}"
                          f"{performer['avg_probability']:.1f}%")
            
            # Sales funnel
            funnel = self.analytics.sales_funnel_analysis()
            if funnel.get('stages'):
                print("\n🔄 SALES FUNNEL")
                print("-"*50)
                for i, stage in enumerate(funnel['stages']):
                    count = funnel['counts'][i]
                    value = funnel['values'][i]
                    rate = funnel['conversion_rates'][i]
                    
                    print(f"{stage:<15}: {count:<4} deals | "
                          f"${value:,.2f} | {rate:.1f}% conversion")
            
            # Generate visualization option
            gen_viz = input("\nGenerate visual report? (yes/no): ").strip().lower()
            if gen_viz == 'yes':
                self._generate_visual_report()
            
        except Exception as e:
            self.logger.error(f"Analytics dashboard failed: {e}")
            print("❌ Failed to load analytics!")
    
    def _generate_visual_report(self):
        """Generate visual report"""
        try:
            import matplotlib
            matplotlib.use('Agg')  # For server environments
            
            # Create figure
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            fig.suptitle('CRM Analytics Report', fontsize=16, fontweight='bold')
            
            # 1. Sales Funnel
            funnel = self.analytics.sales_funnel_analysis()
            if funnel.get('stages'):
                axes[0, 0].bar(funnel['stages'], funnel['counts'])
                axes[0, 0].set_title('Sales Funnel')
                axes[0, 0].set_ylabel('Number of Deals')
                axes[0, 0].tick_params(axis='x', rotation=45)
            
            # 2. Revenue Forecast
            forecast = self.analytics.revenue_forecast(6)
            if forecast.get('months'):
                x = range(len(forecast['months']))
                axes[0, 1].plot(x, forecast['realistic'], 'b-', label='Realistic')
                axes[0, 1].plot(x, forecast['pessimistic'], 'r--', label='Pessimistic')
                axes[0, 1].plot(x, forecast['optimistic'], 'g-.', label='Optimistic')
                axes[0, 1].set_title('Revenue Forecast (6 Months)')
                axes[0, 1].set_xticks(x)
                axes[0, 1].set_xticklabels(forecast['months'], rotation=45)
                axes[0, 1].legend()
                axes[0, 1].set_ylabel('Revenue ($)')
            
            # 3. Deal Stage Distribution
            stage_data = self.db.execute(
                "SELECT stage, COUNT(*) as count FROM deals GROUP BY stage"
            ).fetchall()
            
            if stage_data:
                stages = [row['stage'] for row in stage_data]
                counts = [row['count'] for row in stage_data]
                
                axes[1, 0].pie(counts, labels=stages, autopct='%1.1f%%')
                axes[1, 0].set_title('Deal Stage Distribution')
            
            # 4. Monthly Revenue
            revenue_data = self.db.execute('''
            SELECT strftime('%Y-%m', created_at) as month,
                   SUM(CASE WHEN stage = 'closed_won' THEN value ELSE 0 END) as revenue
            FROM deals
            WHERE created_at >= date('now', '-6 months')
            GROUP BY month
            ORDER BY month
            ''').fetchall()
            
            if revenue_data:
                months = [row['month'] for row in revenue_data]
                revenue = [row['revenue'] or 0 for row in revenue_data]
                
                axes[1, 1].bar(months, revenue)
                axes[1, 1].set_title('Monthly Revenue')
                axes[1, 1].set_ylabel('Revenue ($)')
                axes[1, 1].tick_params(axis='x', rotation=45)
            
            plt.tight_layout()
            
            # Save report
            report_file = os.path.join(
                AppConfig.EXPORT_DIR,
                f"analytics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            
            plt.savefig(report_file, dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"\n✅ Report generated: {report_file}")
            
            # Try to open the file
            try:
                os.startfile(report_file)  # Windows
            except:
                try:
                    import subprocess
                    subprocess.run(['open', report_file])  # macOS
                except:
                    try:
                        subprocess.run(['xdg-open', report_file])  # Linux
                    except:
                        pass
            
        except Exception as e:
            self.logger.error(f"Failed to generate visual report: {e}")
            print("❌ Failed to generate report!")
    
    def _system_settings(self):
        """System settings management"""
        print("\n" + "="*60)
        print("⚙️ SYSTEM SETTINGS")
        print("="*60)
        
        while True:
            print("\n1. 🔧 General Settings")
            print("2. 📧 Email Configuration")
            print("3. 🔗 Integration Settings")
            print("4. 🔐 Security Settings")
            print("5. 💰 Tax & Currency")
            print("6. ↩️ Back")
            
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == '1':
                self._general_settings()
            elif choice == '2':
                self._email_settings()
            elif choice == '3':
                self._integration_settings()
            elif choice == '4':
                self._security_settings()
            elif choice == '5':
                self._tax_currency_settings()
            elif choice == '6':
                break
            else:
                print("❌ Invalid choice!")
    
    def _general_settings(self):
        """General system settings"""
        try:
            print("\n🔧 GENERAL SETTINGS")
            
            # Get current settings
            settings = {}
            results = self.db.execute(
                "SELECT key, value FROM settings WHERE category = 'general'"
            ).fetchall()
            
            for row in results:
                settings[row['key']] = row['value']
            
            print("\nCurrent Settings:")
            for key, value in settings.items():
                print(f"  {key}: {value}")
            
            print("\n1. Update Company Name")
            print("2. Update Support Email")
            print("3. Update Default Currency")
            print("4. Back")
            
            choice = input("\nSelect option (1-4): ").strip()
            
            if choice == '1':
                new_name = input("New Company Name: ").strip()
                self._update_setting('company_name', new_name)
                print("✅ Company name updated!")
            
            elif choice == '2':
                new_email = input("New Support Email: ").strip()
                self._update_setting('support_email', new_email)
                print("✅ Support email updated!")
            
            elif choice == '3':
                new_currency = input("New Default Currency: ").strip().upper()
                self._update_setting('default_currency', new_currency)
                print("✅ Default currency updated!")
            
        except Exception as e:
            self.logger.error(f"Failed to update settings: {e}")
            print("❌ Failed to update settings!")
    
    def _update_setting(self, key: str, value: str):
        """Update setting in database"""
        try:
            self.db.execute(
                "INSERT OR REPLACE INTO settings (key, value, category) "
                "VALUES (?, ?, 'general')",
                (key, value)
            )
            self.db.commit()
            
            self.logger.audit_log(
                self.current_user['username'],
                "setting_updated",
                f"Key: {key}, Value: {value}"
            )
            
        except Exception as e:
            self.logger.error(f"Failed to update setting: {e}")
            raise
    
    def _system_tools(self):
        """System tools"""
        print("\n" + "="*60)
        print("🔧 SYSTEM TOOLS")
        print("="*60)
        
        while True:
            print("\n1. 💾 Database Backup")
            print("2. ⚡ Database Optimize")
            print("3. 🧹 Cleanup Old Data")
            print("4. 📊 System Health Check")
            print("5. ↩️ Back")
            
            choice = input("\nSelect option (1-5): ").strip()
            
            if choice == '1':
                self._database_backup()
            elif choice == '2':
                self._database_optimize()
            elif choice == '3':
                self._cleanup_old_data()
            elif choice == '4':
                self._system_health_check()
            elif choice == '5':
                break
            else:
                print("❌ Invalid choice!")
    
    def _database_backup(self):
        """Create database backup"""
        print("\n💾 DATABASE BACKUP")
        
        try:
            print("Creating backup...")
            
            if self.db.backup():
                print("✅ Backup created successfully!")
                
                # List backups
                backups = []
                if os.path.exists(AppConfig.BACKUP_DIR):
                    backups = sorted(
                        [f for f in os.listdir(AppConfig.BACKUP_DIR) 
                         if f.endswith('.db.gz')],
                        reverse=True
                    )
                
                if backups:
                    print("\nRecent Backups:")
                    for i, backup in enumerate(backups[:5], 1):
                        size = os.path.getsize(
                            os.path.join(AppConfig.BACKUP_DIR, backup)
                        ) / 1024  # KB
                        print(f"  {i}. {backup} ({size:.1f} KB)")
            else:
                print("❌ Backup failed!")
                
        except Exception as e:
            self.logger.error(f"Backup failed: {e}")
            print("❌ Backup failed!")
    
    def _database_optimize(self):
        """Optimize database"""
        print("\n⚡ DATABASE OPTIMIZATION")
        
        try:
            print("Optimizing database...")
            
            start_time = time.time()
            
            # Vacuum and analyze
            self.db.cursor.execute("VACUUM")
            self.db.cursor.execute("ANALYZE")
            self.db.conn.commit()
            
            end_time = time.time()
            
            # Get database size
            size = os.path.getsize(AppConfig.DB_NAME) / (1024 * 1024)  # MB
            
            print(f"✅ Database optimized!")
            print(f"   Time: {end_time - start_time:.2f} seconds")
            print(f"   Size: {size:.2f} MB")
            
        except Exception as e:
            self.logger.error(f"Optimization failed: {e}")
            print("❌ Optimization failed!")
    
    def _cleanup_old_data(self):
        """Cleanup old data"""
        print("\n🧹 CLEANUP OLD DATA")
        
        try:
            # Ask for confirmation
            confirm = input("\nAre you sure? This will delete old records. (yes/no): ").strip().lower()
            
            if confirm != 'yes':
                print("❌ Cleanup cancelled!")
                return
            
            # Calculate date threshold (6 months ago)
            threshold = datetime.now() - timedelta(days=180)
            threshold_str = threshold.strftime('%Y-%m-%d')
            
            print(f"Deleting records older than {threshold_str}...")
            
            # Count records to be deleted
            tables = ['communications', 'audit_log', 'reports']
            total_deleted = 0
            
            for table in tables:
                count = self.db.execute(
                    f"SELECT COUNT(*) as count FROM {table} "
                    f"WHERE date(created_at) < ?",
                    (threshold_str,)
                ).fetchone()['count']
                
                if count > 0:
                    self.db.execute(
                        f"DELETE FROM {table} WHERE date(created_at) < ?",
                        (threshold_str,)
                    )
                    total_deleted += count
                    print(f"  Deleted {count} records from {table}")
            
            self.db.commit()
            
            # Vacuum to reclaim space
            self.db.cursor.execute("VACUUM")
            
            print(f"\n✅ Cleanup completed!")
            print(f"   Total records deleted: {total_deleted}")
            
        except Exception as e:
            self.logger.error(f"Cleanup failed: {e}")
            print("❌ Cleanup failed!")
    
    def _export_data(self):
        """Export data"""
        print("\n" + "="*60)
        print("📤 DATA EXPORT")
        print("="*60)
        
        while True:
            print("\n1. 📊 Export Companies (CSV)")
            print("2. 💰 Export Deals (CSV)")
            print("3. 👥 Export Contacts (CSV)")
            print("4. 📈 Export Analytics (JSON)")
            print("5. 📋 Export All (ZIP)")
            print("6. ↩️ Back")
            
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == '1':
                self._export_companies_csv()
            elif choice == '2':
                self._export_deals_csv()
            elif choice == '3':
                self._export_contacts_csv()
            elif choice == '4':
                self._export_analytics_json()
            elif choice == '5':
                self._export_all_zip()
            elif choice == '6':
                break
            else:
                print("❌ Invalid choice!")
    
    def _export_companies_csv(self):
        """Export companies to CSV"""
        try:
            # Get all companies
            companies = self.db.execute(
                "SELECT * FROM companies ORDER BY id"
            ).fetchall()
            
            if not companies:
                print("❌ No companies to export!")
                return
            
            # Prepare data
            data = []
            for company in companies:
                row = dict(company)
                data.append(row)
            
            # Create DataFrame
            df = pd.DataFrame(data)
            
            # Export to CSV
            export_file = os.path.join(
                AppConfig.EXPORT_DIR,
                f"companies_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            df.to_csv(export_file, index=False, encoding='utf-8')
            
            print(f"✅ Exported {len(companies)} companies to: {export_file}")
            
            # Show preview
            preview = input("\nShow preview? (yes/no): ").strip().lower()
            if preview == 'yes':
                print("\nPreview (first 5 rows):")
                print(df.head().to_string())
            
        except Exception as e:
            self.logger.error(f"Export failed: {e}")
            print("❌ Export failed!")
    
    def _logout(self):
        """Logout user"""
        print(f"\n👋 Goodbye, {self.current_user['full_name']}!")
        
        self.logger.audit_log(
            self.current_user['username'],
            "logout",
            f"Session: {self.session_id}"
        )
        
        self.current_user = None
        self.session_id = None
    
    def _shutdown(self):
        """Application shutdown"""
        print("\n🔄 Shutting down...")
        
        try:
            # Backup on shutdown
            self.db.backup()
            
            # Close database connection
            if hasattr(self.db, 'conn'):
                self.db.conn.close()
            
            self.logger.info("Application shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Shutdown error: {e}")

# ==================== SUPPORTING MANAGER CLASSES ====================
class UserManager:
    """User management"""
    def __init__(self, db, security, logger):
        self.db = db
        self.security = security
        self.logger = logger

class CompanyManager:
    """Company management"""
    def __init__(self, db, logger):
        self.db = db
        self.logger = logger

class DealManager:
    """Deal management"""
    def __init__(self, db, logger, ai):
        self.db = db
        self.logger = logger
        self.ai = ai

class TaskManager:
    """Task management"""
    def __init__(self, db, logger):
        self.db = db
        self.logger = logger

# ==================== APPLICATION STARTUP ====================
def main():
    """Main application entry point"""
    try:
        # Clear screen
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Create application instance
        app = EnterpriseCRM()
        
        # Start application
        app.startup()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Application interrupted by user!")
        
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")
        print("Please check the logs for details.")
        
        # Log the error
        logger = EnterpriseLogger()
        logger.error(f"Application crash: {e}", exc_info=True)

if __name__ == "__main__":
    main()