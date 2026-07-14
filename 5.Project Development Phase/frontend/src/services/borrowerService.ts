import api from './api';
import type { Borrower, BorrowerListResponse } from '../types';

export const borrowerService = {
  async list(page = 1, perPage = 10, search?: string): Promise<BorrowerListResponse> {
    const params: Record<string, string | number> = { page, per_page: perPage };
    if (search) params.search = search;
    const response = await api.get('/borrowers', { params });
    return response.data;
  },

  async get(id: number): Promise<Borrower> {
    const response = await api.get(`/borrowers/${id}`);
    return response.data;
  },

  async create(data: Partial<Borrower>): Promise<Borrower> {
    const response = await api.post('/borrowers', data);
    return response.data;
  },

  async update(id: number, data: Partial<Borrower>): Promise<Borrower> {
    const response = await api.put(`/borrowers/${id}`, data);
    return response.data;
  },

  async delete(id: number): Promise<void> {
    await api.delete(`/borrowers/${id}`);
  },
};
