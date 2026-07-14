export interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  phone?: string;
  avatar_url?: string;
  created_at?: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Borrower {
  id: number;
  user_id: number;
  first_name: string;
  last_name: string;
  email?: string;
  phone?: string;
  date_of_birth?: string;
  address?: string;
  city?: string;
  state?: string;
  zip_code?: string;
  monthly_income: number;
  employment_status?: string;
  employer_name?: string;
  credit_score?: number;
  created_at?: string;
  updated_at?: string;
  loan_count: number;
  total_outstanding: number;
}

export interface BorrowerListResponse {
  items: Borrower[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export interface Loan {
  id: number;
  borrower_id: number;
  loan_name: string;
  lender_name: string;
  loan_type: string;
  principal_amount: number;
  outstanding_amount: number;
  interest_rate: number;
  emi_amount: number;
  tenure_months: number;
  overdue_months: number;
  status: string;
  start_date?: string;
  end_date?: string;
  account_number?: string;
  notes?: string;
  created_at?: string;
  updated_at?: string;
}

export interface LoanListResponse {
  items: Loan[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export interface SettlementRequest {
  outstanding_amount: number;
  monthly_income: number;
  emi_amount: number;
  monthly_expenses: number;
  overdue_months: number;
  interest_rate: number;
  credit_score?: number;
}

export interface SettlementResponse {
  debt_to_income_ratio: number;
  emi_ratio: number;
  financial_stress_score: number;
  settlement_probability: number;
  recommended_settlement_pct: number;
  recommended_monthly_payment: number;
  suggested_repayment_months: number;
  ai_explanation: string;
}

export interface FinancialHealthRequest {
  borrower_id: number;
  monthly_income: number;
  monthly_expenses: number;
  total_emi: number;
  savings: number;
}

export interface FinancialHealth {
  id?: number;
  borrower_id: number;
  monthly_income: number;
  monthly_expenses: number;
  total_emi: number;
  monthly_savings: number;
  debt_to_income_ratio: number;
  emi_ratio: number;
  financial_stress_score: number;
  financial_health_score: number;
  settlement_probability: number;
  recommended_settlement_pct: number;
  recommended_monthly_payment: number;
  suggested_repayment_months: number;
  assessment_date?: string;
}

export interface Negotiation {
  id?: number;
  borrower_id: number;
  loan_id?: number;
  title: string;
  lender_name: string;
  negotiation_type: string;
  generated_content: string;
  created_at?: string;
}

export interface NegotiationListResponse {
  items: Negotiation[];
  total: number;
  page: number;
  per_page: number;
}

export interface DashboardData {
  total_loans: number;
  total_outstanding: number;
  total_principal: number;
  average_emi: number;
  debt_stress_level: string;
  settlement_prediction: number;
  monthly_savings: number;
  active_borrowers: number;
  overdue_loans: number;
  loan_distribution: Record<string, number>;
  status_distribution: Record<string, number>;
  top_lenders: Array<{ name: string; amount: number }>;
  recent_activity: Array<{ type: string; title: string; date: string }>;
}
