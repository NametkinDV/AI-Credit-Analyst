from pydantic import BaseModel

class ElementComparison(BaseModel):
    category: str
    Value1: str
    Value2: str

class ElementAssortment(BaseModel):
    name: str
    type: str
    description: str
    source: str

class ElementFinancial(BaseModel):
    source: str
    values: list[float]

class FinancialData(BaseModel):
    revenue: ElementFinancial
    net_profit: ElementFinancial
    total_assets: ElementFinancial
    equity: ElementFinancial
    long_term_liabilities: ElementFinancial
    short_term_liabilities: ElementFinancial
    accounts_payable: ElementFinancial
    cash: ElementFinancial
    current_assets: ElementFinancial

class Company(BaseModel):
    company_name: str
    company_INN: str
    financial_indicators: FinancialData
    assortment: list[ElementAssortment]

class InputJSON(BaseModel):
    company1: str
    company2: str

class OutputJSON(BaseModel):
   #companies : list[Company]
   comparison : list[ElementComparison]
   limitations: list[str]