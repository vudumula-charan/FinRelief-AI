import api from './api';
import type { FinancialHealthRequest, FinancialHealth } from '../types';

export const financialService = {
  async assess(data: FinancialHealthRequest): Promise<FinancialHealth> {
    const response = await api.post('/financial/health', data);
    return response.data;
  },

  async getAssessment(borrowerId: number): Promise<FinancialHealth> {
    const response = await api.get(`/financial/health/${borrowerId}`);
    return response.data;
  },
};
