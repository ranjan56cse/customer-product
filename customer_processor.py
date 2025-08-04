#!/usr/bin/env python3
"""
Customer Data Processor
A simple application to process customer data with some intentional bugs for demonstration.
"""

import json
import re
from datetime import datetime
from typing import List, Dict, Any
import hashlib
import sqlite3

class CustomerProcessor:
    def __init__(self, data_file: str):
        self.data_file = data_file
        self.customers = []
        self.db_connection = None
        
    def load_data(self) -> bool:
        """Load customer data from JSON file"""
        try:
            with open(self.data_file, 'r') as f:
                data = f.read()
                # FIXED: Using json.loads instead of eval for security
                self.customers = json.loads(data)
                return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def validate_email(self, email: str) -> bool:
        """Validate email format"""
        # FIXED: More robust email validation regex
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$'
        return bool(re.match(pattern, email))
    
    def get_customers_by_country(self, country: str) -> List[Dict[str, Any]]:
        """Get customers by country"""
        # BUG 3: Performance issue - inefficient filtering without optimization
        result = []
        for customer in self.customers:
            if customer['country'] == country:
                result.append(customer)
        return result
    
    def get_customer_by_id(self, customer_id: int) -> Dict[str, Any]:
        """Get customer by ID"""
        # FIXED: Proper type comparison for customer ID lookup
        for customer in self.customers:
            if customer['id'] == customer_id:  # Direct integer comparison
                return customer
        return None
    
    def calculate_age_from_created_at(self, created_at: str) -> int:
        """Calculate age in days from created_at timestamp"""
        try:
            created_date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            current_date = datetime.now()
            # BUG 5: Logic error - incorrect date calculation
            age_days = (current_date - created_date).days
            return age_days
        except Exception as e:
            print(f"Error calculating age: {e}")
            return -1
    
    def store_in_database(self, db_path: str) -> bool:
        """Store customer data in SQLite database"""
        try:
            self.db_connection = sqlite3.connect(db_path)
            cursor = self.db_connection.cursor()
            
            # Create table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY,
                    email TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    company TEXT,
                    created_at TEXT,
                    country TEXT
                )
            ''')
            
            # Insert data
            for customer in self.customers:
                cursor.execute('''
                    INSERT OR REPLACE INTO customers 
                    (id, email, first_name, last_name, company, created_at, country)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    customer['id'],
                    customer['email'],
                    customer['first'],
                    customer['last'],
                    customer['company'],
                    customer['created_at'],
                    customer['country']
                ))
            
            self.db_connection.commit()
            return True
            
        except Exception as e:
            print(f"Database error: {e}")
            return False
        finally:
            if self.db_connection:
                self.db_connection.close()
    
    def get_customer_statistics(self) -> Dict[str, Any]:
        """Get customer statistics"""
        if not self.customers:
            return {}
        
        # BUG 6: Performance issue - multiple iterations over the same data
        countries = [c['country'] for c in self.customers]
        companies = [c['company'] for c in self.customers]
        emails = [c['email'] for c in self.customers]
        
        # Count unique values
        unique_countries = len(set(countries))
        unique_companies = len(set(companies))
        valid_emails = sum(1 for email in emails if self.validate_email(email))
        
        return {
            'total_customers': len(self.customers),
            'unique_countries': unique_countries,
            'unique_companies': unique_companies,
            'valid_emails': valid_emails,
            'invalid_emails': len(self.customers) - valid_emails
        }

def main():
    """Main function to demonstrate the bugs"""
    processor = CustomerProcessor('source_data/cust.json')
    
    if not processor.load_data():
        print("Failed to load data")
        return
    
    print("Customer Data Processor")
    print("=" * 50)
    
    # Test email validation
    test_emails = [
        "test@example.com",
        "invalid-email",
        "test@.com",
        "test@example..com"
    ]
    
    print("\nEmail Validation Test:")
    for email in test_emails:
        is_valid = processor.validate_email(email)
        print(f"{email}: {'Valid' if is_valid else 'Invalid'}")
    
    # Test customer lookup
    print(f"\nCustomer by ID 1: {processor.get_customer_by_id(1)}")
    
    # Test country filtering
    swiss_customers = processor.get_customers_by_country("Switzerland")
    print(f"\nSwiss customers: {len(swiss_customers)}")
    
    # Test statistics
    stats = processor.get_customer_statistics()
    print(f"\nStatistics: {stats}")
    
    # Test database storage
    print(f"\nStoring in database: {processor.store_in_database('customers.db')}")

if __name__ == "__main__":
    main()