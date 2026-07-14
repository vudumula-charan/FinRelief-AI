import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { Brain, Copy, CheckCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import { aiService } from '../services/aiService';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card } from '../components/ui/Card';
import { StatCardSkeleton } from '../components/ui/Skeleton';
import type { SettlementRequest, SettlementResponse } from '../types';

export function SettlementPage() {
  const [result, setResult] = useState<SettlementResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const { register, handleSubmit, formState: { errors } } = useForm<SettlementRequest>({
    defaultValues: {
      outstanding_amount: 50000,
      monthly_income: 5000,
      emi_amount: 1500,
      monthly_expenses: 2000,
      overdue_months: 3,
      interest_rate: 12,
      credit_score: 650,
    },
  });

  const onSubmit = async (data: SettlementRequest) => {
    setLoading(true);
    try {
      const res = await aiService.getSettlement(data);
      setResult(res);
      toast.success('Analysis complete');
    } catch {
      toast.error('Failed to get AI analysis');
    } finally {
      setLoading(false);
    }
  };

  const copyExplanation = () => {
    if (result?.ai_explanation) {
      navigator.clipboard.writeText(result.ai_explanation);
      setCopied(true);
      toast.success('Copied to clipboard');
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
          <Brain className="text-blue-600" size={28} />
          AI Settlement Recommendation
        </h1>
        <p className="text-gray-600 dark:text-gray-400">Get AI-powered settlement analysis and recommendations</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Financial Information">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Input
              label="Outstanding Amount ($)"
              type="number"
              step="0.01"
              error={errors.outstanding_amount?.message}
              {...register('outstanding_amount', { required: 'Required', valueAsNumber: true, min: { value: 0.01, message: 'Must be positive' } })}
            />
            <Input
              label="Monthly Income ($)"
              type="number"
              step="0.01"
              error={errors.monthly_income?.message}
              {...register('monthly_income', { required: 'Required', valueAsNumber: true, min: { value: 0.01, message: 'Must be positive' } })}
            />
            <Input
              label="Current EMI ($)"
              type="number"
              step="0.01"
              error={errors.emi_amount?.message}
              {...register('emi_amount', { required: 'Required', valueAsNumber: true, min: { value: 0.01, message: 'Must be positive' } })}
            />
            <Input
              label="Monthly Expenses ($)"
              type="number"
              step="0.01"
              error={errors.monthly_expenses?.message}
              {...register('monthly_expenses', { required: 'Required', valueAsNumber: true, min: { value: 0, message: 'Cannot be negative' } })}
            />
            <div className="grid grid-cols-2 gap-4">
              <Input
                label="Overdue Months"
                type="number"
                error={errors.overdue_months?.message}
                {...register('overdue_months', { required: 'Required', valueAsNumber: true, min: { value: 0, message: 'Cannot be negative' } })}
              />
              <Input
                label="Interest Rate (%)"
                type="number"
                step="0.01"
                error={errors.interest_rate?.message}
                {...register('interest_rate', { required: 'Required', valueAsNumber: true, min: { value: 0, message: 'Cannot be negative' }, max: { value: 100, message: 'Max 100%' } })}
              />
            </div>
            <Input
              label="Credit Score (optional)"
              type="number"
              helperText="300-850"
              {...register('credit_score', { valueAsNumber: true, min: { value: 300, message: 'Min 300' }, max: { value: 850, message: 'Max 850' } })}
            />
            <Button type="submit" isLoading={loading} className="w-full">
              Analyze with AI
            </Button>
          </form>
        </Card>

        <div className="space-y-6">
          {loading && (
            <div className="space-y-4">
              {[1, 2, 3, 4].map((i) => <StatCardSkeleton key={i} />)}
            </div>
          )}

          {result && !loading && (
            <>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4 text-center">
                  <p className="text-sm text-gray-500 dark:text-gray-400">Debt-to-Income</p>
                  <p className={`text-2xl font-bold ${result.debt_to_income_ratio > 50 ? 'text-red-600' : result.debt_to_income_ratio > 36 ? 'text-orange-600' : 'text-green-600'}`}>
                    {result.debt_to_income_ratio}%
                  </p>
                </div>
                <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4 text-center">
                  <p className="text-sm text-gray-500 dark:text-gray-400">EMI Ratio</p>
                  <p className={`text-2xl font-bold ${result.emi_ratio > 50 ? 'text-red-600' : result.emi_ratio > 36 ? 'text-orange-600' : 'text-green-600'}`}>
                    {result.emi_ratio}%
                  </p>
                </div>
                <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4 text-center">
                  <p className="text-sm text-gray-500 dark:text-gray-400">Financial Stress</p>
                  <p className={`text-2xl font-bold ${result.financial_stress_score < 40 ? 'text-red-600' : result.financial_stress_score < 60 ? 'text-orange-600' : 'text-green-600'}`}>
                    {result.financial_stress_score}/100
                  </p>
                </div>
                <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4 text-center">
                  <p className="text-sm text-gray-500 dark:text-gray-400">Settlement Probability</p>
                  <p className="text-2xl font-bold text-blue-600">{result.settlement_probability}%</p>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4">
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Recommended Settlement</p>
                    <p className="text-xl font-bold text-purple-600">{result.recommended_settlement_pct}%</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Monthly Payment</p>
                    <p className="text-xl font-bold text-green-600">${result.recommended_monthly_payment.toLocaleString()}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Repayment Timeline</p>
                    <p className="text-xl font-bold text-blue-600">{result.suggested_repayment_months} months</p>
                  </div>
                </div>
              </div>

              <Card title="AI Analysis">
                <div className="flex items-center justify-between mb-3">
                  <p className="text-sm font-medium text-gray-700 dark:text-gray-300">Detailed Explanation</p>
                  <button onClick={copyExplanation} className="flex items-center gap-1 text-sm text-blue-600 hover:text-blue-700">
                    {copied ? <CheckCircle size={14} /> : <Copy size={14} />}
                    {copied ? 'Copied' : 'Copy'}
                  </button>
                </div>
                <div className="prose prose-sm dark:prose-invert max-w-none text-gray-700 dark:text-gray-300 whitespace-pre-wrap text-sm leading-relaxed">
                  {result.ai_explanation}
                </div>
              </Card>
            </>
          )}

          {!result && !loading && (
            <Card>
              <div className="text-center py-12">
                <Brain size={48} className="mx-auto text-gray-300 dark:text-gray-600 mb-4" />
                <p className="text-gray-500 dark:text-gray-400">Fill in the financial details and click "Analyze with AI" to get your settlement recommendation</p>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
