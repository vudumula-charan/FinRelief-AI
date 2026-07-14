import api from './api';
import type { Loan, LoanListResponse } from '../types';

export const loanService = {
  async list(
    page = 1,
    perPage = 10,
    borrowerId?: number,
    search?: string,
    status?: string,
  ): Promise<LoanListResponse> {
    const params: Record<string, string | number> = { page, per_page: perPage };
    if (borrowerId) params.borrower_id = borrowerId;
    if (search) params.search = search;
    if (status) params.status = status;
    const response = await api.get('/loans', { params });
    return response.data;
  },

  async get(id: number): Promise<Loan> {
    const response = await api.get(`/loans/${id}`);
    return response.data;
  },

  async create(data: Partial<Loan> & { borrower_id: number }): Promise<Loan> {
    const response = await api.post('/loans', data);
    return response.data;
  },

  async update(id: number, data: Partial<Loan>): Promise<Loan> {
    const response = await api.put(`/loans/${id}`, data);
    return response.data;
  },

  async delete(id: number): Promise<void> {
    await api.delete(`/loans/${id}`);
  },
};
