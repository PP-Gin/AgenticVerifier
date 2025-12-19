import re
from datetime import datetime
from typing import Dict, List
from dataclasses import dataclass

@dataclass
class ConsistencyIssue:
    """Consistency check issue"""
    field: str
    issue_type: str
    description: str
    severity: str  # "low", "medium", "high"

class ConsistencyChecker:
    """Check internal consistency of extracted payment data"""
    
    def __init__(self):
        self.rules = [
            self._check_amount_format,
            self._check_date_validity,
            self._check_reference_format,
            self._check_field_relationships
        ]
    
    def verify_consistency(self, data: Dict[str, str]) -> List[ConsistencyIssue]:
        """Run all consistency checks"""
        issues = []
        
        for rule in self.rules:
            rule_issues = rule(data)
            issues.extend(rule_issues)
        
        return issues
    
    def _check_amount_format(self, data: Dict) -> List[ConsistencyIssue]:
        """Check if amount format is valid"""
        issues = []
        
        amount = data.get('amount', '')
        if not amount:
            return issues
        
        # Extract numeric value
        numeric = re.findall(r'\d+\.?\d*', amount)
        
        if not numeric:
            issues.append(ConsistencyIssue(
                field='amount',
                issue_type='invalid_format',
                description='Amount does not contain numeric value',
                severity='high'
            ))
        elif len(numeric) > 1:
            issues.append(ConsistencyIssue(
                field='amount',
                issue_type='ambiguous_value',
                description='Multiple numeric values found in amount',
                severity='medium'
            ))
        
        return issues
    
    def _check_date_validity(self, data: Dict) -> List[ConsistencyIssue]:
        """Check if date is valid"""
        issues = []
        
        date_str = data.get('date', '')
        if not date_str:
            return issues
        
        # Try common date formats
        formats = ['%d/%m/%Y', '%m/%d/%Y', '%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y %H:%M']
        parsed = False
        
        for fmt in formats:
            try:
                date = datetime.strptime(date_str, fmt)
                
                # Check if date is in future
                if date > datetime.now():
                    issues.append(ConsistencyIssue(
                        field='date',
                        issue_type='future_date',
                        description='Date is in the future',
                        severity='high'
                    ))
                
                parsed = True
                break
            except ValueError:
                continue
        
        if not parsed:
            issues.append(ConsistencyIssue(
                field='date',
                issue_type='invalid_format',
                description='Date format not recognized',
                severity='medium'
            ))
        
        return issues
    
    def _check_reference_format(self, data: Dict) -> List[ConsistencyIssue]:
        """Check reference number format"""
        issues = []
        
        ref = data.get('reference', '')
        if not ref:
            return issues
        
        # Check if reference has minimum length
        if len(ref) < 6:
            issues.append(ConsistencyIssue(
                field='reference',
                issue_type='suspicious_length',
                description='Reference number is unusually short',
                severity='low'
            ))
        
        return issues
    
    def _check_field_relationships(self, data: Dict) -> List[ConsistencyIssue]:
        """Check relationships between fields"""
        issues = []
        
        # Check if sender and recipient are the same
        sender = data.get('sender', '').lower()
        recipient = data.get('recipient', '').lower()
        
        if sender and recipient and sender == recipient:
            issues.append(ConsistencyIssue(
                field='sender/recipient',
                issue_type='same_party',
                description='Sender and recipient appear to be the same',
                severity='high'
            ))
        
        return issues

# Test
if __name__ == "__main__":
    checker = ConsistencyChecker()
    print("✓ Consistency Checker initialized")
