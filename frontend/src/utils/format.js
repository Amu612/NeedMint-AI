export const formatScore = (score) => {
  if (score === undefined || score === null) return '0.0';
  return Number(score).toFixed(1);
};

export const formatPercent = (value) => {
  if (value === undefined || value === null) return '0%';
  return `${Math.round(value)}%`;
};

export const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A';
  try {
    const d = new Date(dateStr);
    return d.toLocaleDateString(undefined, {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  } catch (e) {
    return dateStr;
  }
};

export const getScoreColor = (score) => {
  if (score >= 70) return 'text-emerald-400 border-emerald-500/30 bg-emerald-500/10';
  if (score >= 40) return 'text-amber-400 border-amber-500/30 bg-amber-500/10';
  return 'text-rose-400 border-rose-500/30 bg-rose-500/10';
};

export const getVerdictColor = (verdict) => {
  const v = String(verdict).toUpperCase();
  if (v === 'ACCEPT' || v === 'STRONG_DEMAND' || v === 'NO_CONTRADICTIONS') {
    return 'text-emerald-400 border-emerald-500/30 bg-emerald-500/10';
  }
  if (v === 'INVESTIGATE' || v === 'CAUTION' || v === 'MODERATE_DEMAND' || v === 'MODERATE_COMPETITION') {
    return 'text-amber-400 border-amber-500/30 bg-amber-500/10';
  }
  return 'text-rose-400 border-rose-500/30 bg-rose-500/10';
};

export const truncateText = (text, maxLen = 120) => {
  if (!text) return '';
  if (text.length <= maxLen) return text;
  return `${text.slice(0, maxLen)}...`;
};
