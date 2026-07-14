export function parseApiError(error: unknown, fallback = 'Something went wrong'): string {
  if (
    error &&
    typeof error === 'object' &&
    'response' in error
  ) {
    const axiosError = error as { response?: { data?: { detail?: unknown } } };
    const detail = axiosError?.response?.data?.detail;

    if (typeof detail === 'string') return detail;

    if (Array.isArray(detail)) {
      const messages = detail
        .map((item: { msg?: string }) => (typeof item === 'object' && item !== null && 'msg' in item ? item.msg : null))
        .filter(Boolean);
      if (messages.length > 0) return messages.join('; ');
    }
  }

  if (error instanceof Error && error.message) return error.message;

  return fallback;
}
