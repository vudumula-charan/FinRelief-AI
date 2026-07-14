import api from './api';
import type { Negotiation, NegotiationListResponse } from '../types';

export const negotiationService = {
  async generate(data: {
    borrower_id: number;
    loan_id?: number;
    lender_name: string;
    negotiation_type: string;
    additional_context?: string;
  }): Promise<Negotiation> {
    const response = await api.post('/negotiation/generate', data);
    return response.data;
  },

  async listHistory(
    page = 1,
    perPage = 10,
    borrowerId?: number,
    search?: string,
  ): Promise<NegotiationListResponse> {
    const params: Record<string, string | number> = { page, per_page: perPage };
    if (borrowerId) params.borrower_id = borrowerId;
    if (search) params.search = search;
    const response = await api.get('/negotiation/history', { params });
    return response.data;
  },

  async get(id: number): Promise<Negotiation> {
    const response = await api.get(`/negotiation/history/${id}`);
    return response.data;
  },

  async delete(id: number): Promise<void> {
    await api.delete(`/negotiation/history/${id}`);
  },
};
