import { useState, useEffect } from 'react';
import { Clock, Search, Trash2, Eye, X } from 'lucide-react';
import toast from 'react-hot-toast';
import { negotiationService } from '../services/negotiationService';
import { Button } from '../components/ui/Button';
import { Modal } from '../components/ui/Modal';
import { Pagination } from '../components/ui/Pagination';
import { TableSkeleton } from '../components/ui/Skeleton';
import { usePagination } from '../hooks/usePagination';
import type { Negotiation } from '../types';

export function HistoryPage() {
  const [negotiations, setNegotiations] = useState<Negotiation[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState<Negotiation | null>(null);
  const { page, perPage, goToPage } = usePagination();

  const loadHistory = async () => {
    setLoading(true);
    try {
      const data = await negotiationService.listHistory(page, perPage, undefined, search || undefined);
      setNegotiations(data.items);
      setTotal(data.total);
      setTotalPages(Math.ceil(data.total / perPage));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadHistory(); }, [page, search]);

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this negotiation?')) return;
    try {
      await negotiationService.delete(id);
      toast.success('Deleted');
      loadHistory();
    } catch {
      toast.error('Failed to delete');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
          <Clock className="text-orange-600" size={28} />
          Negotiation History
        </h1>
        <p className="text-gray-600 dark:text-gray-400">{total} records found</p>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
        <div className="p-4 border-b border-gray-200 dark:border-gray-700">
          <div className="relative">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Search history..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-4 py-2 border border-gray-200 dark:border-gray-700 rounded-lg bg-gray-50 dark:bg-gray-800 text-sm"
            />
          </div>
        </div>

        {loading ? (
          <div className="p-6"><TableSkeleton rows={5} cols={5} /></div>
        ) : negotiations.length === 0 ? (
          <div className="p-12 text-center">
            <Clock size={48} className="mx-auto text-gray-300 dark:text-gray-600 mb-4" />
            <p className="text-gray-500 dark:text-gray-400">No negotiation history found</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200 dark:divide-gray-700">
            {negotiations.map((n) => (
              <div key={n.id} className="flex items-center justify-between px-6 py-4 hover:bg-gray-50 dark:hover:bg-gray-700/50">
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-900 dark:text-white truncate">{n.title}</p>
                  <p className="text-sm text-gray-500 dark:text-gray-400">
                    {n.lender_name} &middot; {n.negotiation_type} &middot;
                    {n.created_at ? ` ${new Date(n.created_at).toLocaleDateString()}` : ''}
                  </p>
                </div>
                <div className="flex items-center gap-2 ml-4">
                  <button onClick={() => setSelected(n)} className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg">
                    <Eye size={16} className="text-blue-500" />
                  </button>
                  <button onClick={() => handleDelete(n.id!)} className="p-2 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg">
                    <Trash2 size={16} className="text-red-500" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        <div className="p-4">
          <Pagination page={page} totalPages={totalPages} onPageChange={goToPage} />
        </div>
      </div>

      <Modal isOpen={!!selected} onClose={() => setSelected(null)} title={selected?.title || ''} size="xl">
        <div className="space-y-4">
          <div className="flex items-center gap-4 text-sm text-gray-500 dark:text-gray-400">
            <span>Lender: {selected?.lender_name}</span>
            <span>Type: {selected?.negotiation_type}</span>
            <span>Date: {selected?.created_at ? new Date(selected.created_at).toLocaleDateString() : ''}</span>
          </div>
          <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-4 max-h-[400px] overflow-y-auto">
            <pre className="whitespace-pre-wrap text-sm text-gray-700 dark:text-gray-300 font-mono leading-relaxed">
              {selected?.generated_content}
            </pre>
          </div>
          <div className="flex justify-end">
            <Button variant="secondary" onClick={() => setSelected(null)}>
              <X size={16} className="mr-1" /> Close
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
