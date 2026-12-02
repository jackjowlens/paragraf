import json
from enum import Enum

from pydantic import BaseModel

class DangerEn(str,Enum):
    WARNING = 'WARNING'
    SAFE = 'SAFE'
    CRITICAL = 'CRITICAL'

class CodeTrap(str,Enum):
    ASYMMETRIC_PENALTY = 'ASYMMETRIC_PENALTY'
    UNLIMITED_LIABILITY = 'UNLIMITED_LIABILITY'
    EXTENDED_PAYMENT_TERMS = 'EXTENDED_PAYMENT_TERMS'
    UNREASONABLE_ACCEPTANCE = 'UNREASONABLE_ACCEPTANCE'
    UNFAVORABLE_JURISDICTION = 'UNFAVORABLE_JURISDICTION'  
    UNILATERAL_TERMINATION = 'UNILATERAL_TERMINATION'  
    OTHER = 'OTHER'
    
class FindingDetails(BaseModel):
    tag: CodeTrap
    severity: DangerEn
    problematic_excerpt: str| None=None
    explanatation: str | None=None
    civic_code_article: str | None=None

class UserRequest(BaseModel):
    clause_str: str 
    user_role: str | None=None
    contract_type: str | None=None
    temperature: float = 0.52

class ClauseResponse(BaseModel):
    risk_lvl: DangerEn
    has_r_f: bool
    problems: list[FindingDetails]
    suggest_safe_line: str | None=None
    summary: str



