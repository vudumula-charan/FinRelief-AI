import { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { Plus, Edit, Trash2, Search, CreditCard } from 'lucide-react';
import toast from 'react-hot-toast';
import { loanService } from '../services/loanService';
import { borrowerService } from '../services/borrowerService';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Select } from '../components/ui/Select';
import { Modal } from '../components/ui/Modal';
import { Table } from '../components/ui/Table';
import { Pagination } from '../components/ui/Pagination';
import { getStatusBadge } from '../components/ui/Badge';
import { TableSkeleton } from '../components/ui/Skeleton';
import { usePagination } from '../hooks/usePagination';
import { parseApiError } from '../utils/apiErrors';
import { useDebounce } from '../hooks/useDebounce';
import type { Loan, Borrower } from '../types';

const loanTypes = [
  { value: 'personal', label: 'Personal' },
  { value: 'home', label: 'Home' },
  { value: 'car', label: 'Car' },
  { value: 'education', label: 'Education' },
  { value: 'business', label: 'Business' },
  { value: 'credit_card', label: 'Credit Card' },
  { value: 'medical', label: 'Medical' },
  { value: 'other', label: 'Other' },
];

const statusOptions = [
  { value: '', label: 'All Statuses' },
  { value: 'active', label: 'Active' },
  { value: 'closed', label: 'Closed' },
  { value: 'defaulted', label: 'Defaulted' },
  { value: 'restructured', label: 'Restructured' },
  { value: 'settled', label: 'Settled' },
];

export function LoansPage() {
  const [loans, setLoans] = useState<Loan[]>([]);
  const [borrowers, setBorrowers] = useState<Borrower[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const debouncedSearch = useDebounce(search, 300);
  const [statusFilter, setStatusFilter] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState<Loan | null>(null);
  const { page, perPage, goToPage } = usePagination();
  const { register, handleSubmit, reset, formState: { errors } } = useForm<Partial<Loan>>();

  const loadLoans = async () => {
    setLoading(true);
    try {
      const data = await loanService.list(page, perPage, undefined, debouncedSearch || undefined, statusFilter || undefined);
      setLoans(data.items);
      setTotal(data.total);
      setTotalPages(data.pages);
    } finally {
      setLoading(false);
    }
  };

  const loadBorrowers = async () => {
    try {
      const data = await borrowerService.list(1, 100);
      setBorrowers(data.items);
    } catch {
      toast.error('Failed to load borrowers');
    }
  };

  useEffect(() => { loadBorrowers(); }, []);
  useEffect(() => { loadLoans(); }, [page, debouncedSearch, statusFilter]);

  const openCreate = () => {
    if (borrowers.length === 0) {
      toast.error('Create a borrower first before adding a loan');
      return;
    }
    setEditing(null);
    reset({
      loan_name: '', lender_name: '', loan_type: 'personal',
      principal_amount: 0, outstanding_amount: 0, interest_rate: 0,
      emi_amount: 0, tenure_months: 12, overdue_months: 0,
      status: 'active', borrower_id: borrowers[0]?.id,
    });
    setShowModal(true);
  };

  const openEdit = (loan: Loan) => {
    setEditing(loan);
    reset(loan);
    setShowModal(true);
  };

  const onSubmit = async (data: Partial<Loan>) => {
    try {
      if (editing) {
        const { id, created_at, updated_at, ...payload } = data;
        await loanService.update(editing.id, payload);
        toast.success('Loan updated');
      } else {
        const { id, created_at, updated_at, ...payload } = data;
        await loanService.create(payload as Partial<Loan> & { borrower_id: number });
        toast.success('Loan created');
      }
      setShowModal(false);
      loadLoans();
    } catch (error: unknown) {
      toast.error(parseApiError(error, 'Operation failed'));
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this loan?')) return;
    try {
      await loanService.delete(id);
      toast.success('Loan deleted');
      loadLoans();
    } catch {
      toast.error('Failed to delete loan');
    }
  };

  const columns = [
    { key: 'name', header: 'Loan Name', render: (l: Loan) => <span className="font-medium">{l.loan_name}</span> },
    { key: 'lender', header: 'Lender', render: (l: Loan) => l.lender_name },
    { key: 'type', header: 'Type', render: (l: Loan) => l.loan_type.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase()) },
    { key: 'outstanding', header: 'Outstanding', render: (l: Loan) => `$${l.outstanding_amount.toLocaleString()}` },
    { key: 'emi', header: 'EMI', render: (l: Loan) => `$${l.emi_amount.toLocaleString()}` },
    { key: 'rate', header: 'Rate', render: (l: Loan) => `${l.interest_rate}%` },
    { key: 'overdue', header: 'Overdue', render: (l: Loan) => <span className={l.overdue_months > 0 ? 'text-red-600 font-medium' : ''}>{l.overdue_months}mo</span> },
    { key: 'status', header: 'Status', render: (l: Loan) => getStatusBadge(l.status) },
    {
      key: 'actions', header: '',
      render: (l: Loan) => (
        <div className="flex items-center gap-2">
          <button onClick={() => openEdit(l)} className="p-1.5 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg">
            <Edit size={16} className="text-gray-500" />
          </button>
          <button onClick={() => handleDelete(l.id)} className="p-1.5 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg">
            <Trash2 size={16} className="text-red-500" />
          </button>
        </div>
      ),
    },
  ];

  const borrowerOptions = borrowers.map((b) => ({ value: b.id, label: `${b.first_name} ${b.last_name}` }));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Loans</h1>
          <p className="text-gray-600 dark:text-gray-400">{total} loans total</p>
        </div>
        <Button onClick={openCreate}>
          <Plus size={18} className="mr-2" /> Add Loan
        </Button>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
        <div className="p-4 border-b border-gray-200 dark:border-gray-700 flex gap-3">
          <div className="relative flex-1">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Search loans..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-4 py-2 border border-gray-200 dark:border-gray-700 rounded-lg bg-gray-50 dark:bg-gray-800 text-sm"
            />
          </div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 border border-gray-200 dark:border-gray-700 rounded-lg bg-gray-50 dark:bg-gray-800 text-sm"
          >
            {statusOptions.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>

        {loading ? (
          <div className="p-6"><TableSkeleton rows={5} cols={8} /></div>
        ) : loans.length === 0 ? (
          <div className="p-12 text-center">
            <CreditCard size={48} className="mx-auto text-gray-300 dark:text-gray-600 mb-4" />
            <p className="text-gray-500 dark:text-gray-400">No loans found</p>
          </div>
        ) : (
          <Table columns={columns} data={loans} />
        )}

        <div className="p-4">
          <Pagination page={page} totalPages={totalPages} onPageChange={goToPage} />
        </div>
      </div>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={editing ? 'Edit Loan' : 'Add Loan'} size="lg">
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          {!editing && (
            <Select label="Borrower" options={borrowerOptions} error={errors.borrower_id?.message} {...register('borrower_id', { valueAsNumber: true, required: 'Borrower is required' })} />
          )}
          <div className="grid grid-cols-2 gap-4">
            <Input label="Loan Name" error={errors.loan_name?.message} {...register('loan_name', { required: 'Required' })} />
            <Input label="Lender Name" error={errors.lender_name?.message} {...register('lender_name', { required: 'Required' })} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Select label="Loan Type" options={loanTypes} {...register('loan_type')} />
            <Select label="Status" options={statusOptions.filter(o => o.value)} {...register('status')} />
          </div>
          <div className="grid grid-cols-3 gap-4">
            <Input label="Principal" type="number" step="0.01" {...register('principal_amount', { valueAsNumber: true, required: 'Required' })} />
            <Input label="Outstanding" type="number" step="0.01" {...register('outstanding_amount', { valueAsNumber: true, required: 'Required' })} />
            <Input label="Interest Rate (%)" type="number" step="0.01" {...register('interest_rate', { valueAsNumber: true, required: 'Required' })} />
          </div>
          <div className="grid grid-cols-3 gap-4">
            <Input label="EMI Amount" type="number" step="0.01" {...register('emi_amount', { valueAsNumber: true, required: 'Required' })} />
            <Input label="Tenure (months)" type="number" {...register('tenure_months', { valueAsNumber: true, required: 'Required' })} />
            <Input label="Overdue (months)" type="number" {...register('overdue_months', { valueAsNumber: true })} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Start Date" type="date" {...register('start_date')} />
            <Input label="End Date" type="date" {...register('end_date')} />
          </div>
          <Input label="Account Number" {...register('account_number')} />
          <Input label="Notes" {...register('notes')} />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" type="button" onClick={() => setShowModal(false)}>Cancel</Button>
            <Button type="submit">{editing ? 'Update' : 'Create'}</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
