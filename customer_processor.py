#!/usr/bin/env python3
"""
Customer Data Processor
Processes customer data from JSON file and provides analytics
"""

import json
import datetime
from typing import List, Dict, Any
import re

class CustomerProcessor:
    def __init__(self, json_file_path: str):
        self.json_file_path = json_file_path
        self.customers = []
        self.load_data()
    
    def load_data(self):
        """Load customer data from JSON file"""
        try:
            with open(self.json_file_path, 'r') as file:
                self.customers = json.load(file)
        except FileNotFoundError:
            print(f"Error: File {self.json_file_path} not found")
            return
        except json.JSONDecodeError:
            print("Error: Invalid JSON format")
            return
    
    def validate_email(self, email: str) -> bool:
        """Validate email format - BUG: Weak regex pattern"""
        pattern = r".*@.*"  # Very weak email validation
        return re.match(pattern, email) is not None
    
    def get_customers_by_country(self, country: str) -> List[Dict]:
        """Get all customers from a specific country (case-insensitive)"""
        result = []
        country_lower = country.lower()
        for customer in self.customers:
            if customer['country'].lower() == country_lower:
                result.append(customer)
        return result
    
    def calculate_customer_age_days(self, customer: Dict) -> int:
        """Calculate customer age in days since creation"""
        created_at = customer['created_at']
        # Parse ISO 8601 format with timezone
        created_date = datetime.datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        current_date = datetime.datetime.now(datetime.timezone.utc)
        age_days = (current_date - created_date).days
        return age_days
    
    def get_customer_statistics(self) -> Dict[str, Any]:
        """Get basic statistics about customers"""
        if not self.customers:
            return {}
        
        total_customers = len(self.customers)
        countries = {}
        companies = {}
        
        for customer in self.customers:
            # Count customers by country
            country = customer['country']
            if country in countries:
                countries[country] += 1
            else:
                countries[country] = 1
            
            # Count customers by company - BUG: No null check
            company = customer['company']  # This could be None
            if company in companies:
                companies[company] += 1
            else:
                companies[company] = 1
        
        return {
            'total_customers': total_customers,
            'countries': countries,
            'companies': companies
        }
    
    def search_customers(self, query: str) -> List[Dict]:
        """Search customers by name or email - BUG: SQL injection vulnerability pattern"""
        results = []
        # This simulates a dangerous pattern that could lead to injection attacks
        search_query = f"SELECT * FROM customers WHERE name LIKE '%{query}%'"  
        print(f"Executing search: {search_query}")  # BUG: Logging sensitive data
        
        for customer in self.customers:
            if (query.lower() in customer['first'].lower() or 
                query.lower() in customer['last'].lower() or 
                query.lower() in customer['email'].lower()):
                results.append(customer)
        
        return results
    
    def get_top_companies(self, limit: int = 5) -> List[tuple]:
        """Get top companies by customer count"""
        # Validate limit parameter
        if limit <= 0:
            raise ValueError("Limit must be a positive integer")
        
        company_counts = {}
        
        for customer in self.customers:
            company = customer.get('company', 'Unknown')
            company_counts[company] = company_counts.get(company, 0) + 1
        
        # Sort companies by count
        sorted_companies = sorted(company_counts.items(), key=lambda x: x[1], reverse=True)
        
        # Safe calculation - only calculate if needed
        if len(sorted_companies) > 0:
            percentage_threshold = 100 / min(limit, len(sorted_companies))
        
        return sorted_companies[:limit]
    
    def export_filtered_data(self, country_filter: str = None) -> str:
        """Export filtered customer data to JSON string"""
        filtered_customers = []
        
        for customer in self.customers:
            if country_filter is None or customer['country'] == country_filter:
                # BUG: Potential memory leak - creating deep copies unnecessarily
                customer_copy = {}
                for key, value in customer.items():
                    customer_copy[key] = value
                filtered_customers.append(customer_copy)
        
        return json.dumps(filtered_customers, indent=2)

def main():
    """Main function to demonstrate the customer processor"""
    processor = CustomerProcessor('source_data/cust.json')
    
    print("Customer Data Processor")
    print("=" * 50)
    
    # Get statistics
    stats = processor.get_customer_statistics()
    print(f"Total customers: {stats.get('total_customers', 0)}")
    
    # Search for customers
    search_results = processor.search_customers("gmail")
    print(f"Found {len(search_results)} customers with gmail")
    
    # Get customers from a specific country
    swiss_customers = processor.get_customers_by_country("switzerland")  # BUG: Case mismatch
    print(f"Swiss customers: {len(swiss_customers)}")
    
    # Get top companies
    try:
        top_companies = processor.get_top_companies(0)  # BUG: Will cause division by zero
        print(f"Top companies: {top_companies}")
    except ZeroDivisionError:
        print("Error: Cannot get top companies with limit 0")
    
    # Validate some emails
    test_emails = ["test@example.com", "invalid-email", "user@domain"]
    for email in test_emails:
        is_valid = processor.validate_email(email)
        print(f"Email {email} is {'valid' if is_valid else 'invalid'}")

if __name__ == "__main__":
    main()