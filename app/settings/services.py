from decimal import Decimal
from app.models import Company

def get_active_company(): return Company.query.filter_by(is_active=True).order_by(Company.id).first()
def currency_symbol():
    company = get_active_company()
    return company.financial.currency_symbol if company and company.financial else "₹"
def format_currency(amount):
    company = get_active_company(); precision = company.financial.decimal_precision if company and company.financial else 2
    return f"{currency_symbol()}{Decimal(amount or 0):,.{precision}f}"
def formatted_address(company=None):
    company = company or get_active_company()
    if not company or not company.address: return ""
    a=company.address; lines=[company.name, ", ".join(filter(None,[a.address_line_1,a.address_line_2])), ", ".join(filter(None,[a.city,a.district,a.state,a.postal_code])), a.country_code]
    return "\n".join(filter(None,lines))
