import { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { Plus, Edit, Trash2, Search, Users } from 'lucide-react';
import toast from 'react-hot-toast';
import { borrowerService } from '../services/borrowerService';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Modal } from '../components/ui/Modal';
import { Table } from '../components/ui/Table';
import { Pagination } from '../components/ui/Pagination';
import { TableSkeleton } from '../components/ui/Skeleton';
import { usePagination } from '../hooks/usePagination';
import { useDebounce } from '../hooks/useDebounce';
import { parseApiError } from '../utils/apiErrors';
import type { Borrower } from '../types';

export function BorrowersPage() {
  const [borrowers, setBorrowers] = useState<Borrower[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const debouncedSearch = useDebounce(search, 300);
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState<Borrower | null>(null);
  const { page, perPage, goToPage } = usePagination();
  const { register, handleSubmit, reset, formState: { errors } } = useForm<Partial<Borrower>>();

  const loadBorrowers = async () => {
    setLoading(true);
    try {
      const data = await borrowerService.list(page, perPage, debouncedSearch || undefined);
      setBorrowers(data.items);
      setTotal(data.total);
      setTotalPages(data.pages);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadBorrowers(); }, [page, debouncedSearch]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    goToPage(1);
    loadBorrowers();
  };

  const openCreate = () => {
    setEditing(null);
    reset({ first_name: '', last_name: '', email: '', phone: '', monthly_income: 0, credit_score: undefined });
    setShowModal(true);
  };

  const openEdit = (borrower: Borrower) => {
    setEditing(borrower);
    reset(borrower);
    setShowModal(true);
  };

  const onSubmit = async (data: Partial<Borrower>) => {
    try {
      if (editing) {
        await borrowerService.update(editing.id, data);
        toast.success('Borrower updated');
      } else {
        await borrowerService.create(data);
        toast.success('Borrower created');
      }
      setShowModal(false);
      loadBorrowers();
    } catch (error: unknown) {
      toast.error(parseApiError(error, 'Operation failed'));
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this borrower?')) return;
    try {
      await borrowerService.delete(id);
      toast.success('Borrower deleted');
      loadBorrowers();
    } catch {
      toast.error('Failed to delete borrower');
    }
  };

  const columns = [
    { key: 'name', header: 'Name', render: (b: Borrower) => <span className="font-medium">{b.first_name} {b.last_name}</span> },
    { key: 'email', header: 'Email', render: (b: Borrower) => b.email || '-' },
    { key: 'phone', header: 'Phone', render: (b: Borrower) => b.phone || '-' },
    { key: 'income', header: 'Monthly Income', render: (b: Borrower) => `$${b.monthly_income.toLocaleString()}` },
    { key: 'credit', header: 'Credit Score', render: (b: Borrower) => b.credit_score?.toString() || '-' },
    { key: 'loans', header: 'Loans', render: (b: Borrower) => b.loan_count.toString() },
    { key: 'outstanding', header: 'Outstanding', render: (b: Borrower) => `$${b.total_outstanding.toLocaleString()}` },
    {
      key: 'actions',
      header: '',
      render: (b: Borrower) => (
        <div className="flex items-center gap-2">
          <button onClick={() => openEdit(b)} className="p-1.5 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg">
            <Edit size={16} className="text-gray-500" />
          </button>
          <button onClick={() => handleDelete(b.id)} className="p-1.5 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg">
            <Trash2 size={16} className="text-red-500" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Borrowers</h1>
          <p className="text-gray-600 dark:text-gray-400">{total} borrowers total</p>
        </div>
        <Button onClick={openCreate}>
          <Plus size={18} className="mr-2" /> Add Borrower
        </Button>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
        <div className="p-4 border-b border-gray-200 dark:border-gray-700">
          <form onSubmit={handleSearch} className="flex gap-3">
            <div className="relative flex-1">
              <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                placeholder="Search borrowers..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full pl-9 pr-4 py-2 border border-gray-200 dark:border-gray-700 rounded-lg bg-gray-50 dark:bg-gray-800 text-sm"
              />
            </div>
            <Button type="submit" variant="secondary">Search</Button>
          </form>
        </div>

        {loading ? (
          <div className="p-6"><TableSkeleton rows={5} cols={6} /></div>
        ) : borrowers.length === 0 ? (
          <div className="p-12 text-center">
            <Users size={48} className="mx-auto text-gray-300 dark:text-gray-600 mb-4" />
            <p className="text-gray-500 dark:text-gray-400">No borrowers found</p>
          </div>
        ) : (
          <Table columns={columns} data={borrowers} />
        )}

        <div className="p-4">
          <Pagination page={page} totalPages={totalPages} onPageChange={goToPage} />
        </div>
      </div>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={editing ? 'Edit Borrower' : 'Add Borrower'} size="lg">
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="First Name"
              error={errors.first_name?.message}
              {...register('first_name', { required: 'Required' })}
            />
            <Input
              label="Last Name"
              error={errors.last_name?.message}
              {...register('last_name', { required: 'Required' })}
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Email" type="email" {...register('email')} />
            <Input label="Phone" {...register('phone')} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Monthly Income" type="number" step="0.01" {...register('monthly_income', { valueAsNumber: true })} />
            <Input label="Credit Score" type="number" {...register('credit_score', { valueAsNumber: true })} />
          </div>
          <Input label="Address" {...register('address')} />
          <div className="grid grid-cols-3 gap-4">
            <Input label="City" {...register('city')} />
            <Input label="State" {...register('state')} />
            <Input label="ZIP Code" {...register('zip_code')} />
          </div>
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)}>Cancel</Button>
            <Button type="submit">{editing ? 'Update' : 'Create'}</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
