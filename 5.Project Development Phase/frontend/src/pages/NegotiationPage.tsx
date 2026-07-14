import { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { MessageSquare, Copy, CheckCircle, Download } from 'lucide-react';
import toast from 'react-hot-toast';
import { negotiationService } from '../services/negotiationService';
import { borrowerService } from '../services/borrowerService';
import { loanService } from '../services/loanService';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Select } from '../components/ui/Select';
import { Card } from '../components/ui/Card';
import type { Borrower, Loan } from '../types';

interface NegotiationForm {
  borrower_id: number;
  loan_id?: number;
  lender_name: string;
  negotiation_type: string;
  additional_context?: string;
}

export function NegotiationPage() {
  const [borrowers, setBorrowers] = useState<Borrower[]>([]);
  const [loans, setLoans] = useState<Loan[]>([]);
  const [result, setResult] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const {
  register,
  handleSubmit,
  watch,
  formState: { errors },
} = useForm<NegotiationForm>({
  defaultValues: {
    borrower_id: undefined,
    negotiation_type: "",
  },
});

  const watchBorrowerId = watch('borrower_id');

  useEffect(() => {
    borrowerService.list(1, 100)
      .then((data) => setBorrowers(data.items))
      .catch(() => toast.error('Failed to load borrowers'));
  }, []);

  useEffect(() => {
    if (watchBorrowerId) {
      loanService.list(1, 100, watchBorrowerId)
        .then((data) => setLoans(data.items))
        .catch(() => toast.error('Failed to load loans'));
    }
  }, [watchBorrowerId]);

  const onSubmit = async (data: NegotiationForm) => {
    setLoading(true);
    try {
      const res = await negotiationService.generate({
        borrower_id: data.borrower_id,
        loan_id: data.loan_id || undefined,
        lender_name: data.lender_name,
        negotiation_type: data.negotiation_type,
        additional_context: data.additional_context,
      });
      setResult(res.generated_content);
      toast.success('Negotiation generated');
    } catch {
      toast.error('Failed to generate negotiation');
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(result);
    setCopied(true);
    toast.success('Copied to clipboard');
    setTimeout(() => setCopied(false), 2000);
  };

  const downloadAsText = () => {
    const blob = new Blob([result], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `negotiation-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const borrowerOptions = borrowers.map((b) => ({
    value: b.id,
    label: `${b.first_name} ${b.last_name}`,
  }));

  const loanOptions = loans.map((l) => ({
    value: l.id,
    label: `${l.loan_name} - ${l.lender_name}`,
  }));

  const typeOptions = [
    { value: 'settlement letter', label: 'Settlement Letter' },
    { value: 'negotiation email', label: 'Negotiation Email' },
    { value: 'hardship letter', label: 'Hardship Letter' },
    { value: 'payment plan request', label: 'Payment Plan Request' },
    { value: 'debt restructuring request', label: 'Debt Restructuring Request' },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
          <MessageSquare className="text-purple-600" size={28} />
          Negotiation Generator
        </h1>
        <p className="text-gray-600 dark:text-gray-400">Generate professional negotiation letters with AI</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Generate Negotiation">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Select
              label="Borrower"
              options={borrowerOptions}
              error={errors.borrower_id?.message}
              {...register('borrower_id', { required: 'Select a borrower', valueAsNumber: true })}
            />

            {loanOptions.length > 0 && (
              <Select
                label="Loan (Optional)"
                options={[{ value: 0, label: 'All Loans' }, ...loanOptions]}
                {...register('loan_id', { valueAsNumber: true })}
              />
            )}

            <Input
              label="Lender Name"
              placeholder="e.g., HDFC Bank"
              error={errors.lender_name?.message}
              {...register('lender_name', { required: 'Lender name is required' })}
            />

            <Select
              label="Negotiation Type"
              options={typeOptions}
              error={errors.negotiation_type?.message}
              {...register('negotiation_type', { required: 'Select a type' })}
            />

            <div className="space-y-1">
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300">
                Additional Context (Optional)
              </label>
              <textarea
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-800 dark:border-gray-600 dark:text-white"
                rows={3}
                placeholder="Describe your financial situation, reasons for hardship..."
                {...register('additional_context')}
              />
            </div>

            <Button type="submit" isLoading={loading} className="w-full">
              Generate with AI
            </Button>
          </form>
        </Card>

        <Card title="Generated Output">
          {result ? (
            <div>
              <div className="flex items-center gap-2 mb-4">
                <Button variant="secondary" size="sm" onClick={copyToClipboard}>
                  {copied ? <CheckCircle size={14} className="mr-1" /> : <Copy size={14} className="mr-1" />}
                  {copied ? 'Copied' : 'Copy'}
                </Button>
                <Button variant="secondary" size="sm" onClick={downloadAsText}>
                  <Download size={14} className="mr-1" />
                  Download .txt
                </Button>
              </div>
              <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-4 max-h-[500px] overflow-y-auto">
                <pre className="whitespace-pre-wrap text-sm text-gray-700 dark:text-gray-300 font-mono leading-relaxed">
                  {result}
                </pre>
              </div>
            </div>
          ) : (
            <div className="text-center py-12">
              <MessageSquare size={48} className="mx-auto text-gray-300 dark:text-gray-600 mb-4" />
              <p className="text-gray-500 dark:text-gray-400">
                Fill in the details and click "Generate with AI" to create your negotiation document
              </p>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
