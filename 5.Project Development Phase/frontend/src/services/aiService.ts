import api from './api';
import type { SettlementRequest, SettlementResponse } from '../types';

export const aiService = {
  async getSettlement(data: SettlementRequest): Promise<SettlementResponse> {
    const response = await api.post('/ai/settlement', data);
    return response.data;
  },
};
