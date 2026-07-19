import React from 'react';

export const SchemaPreview = ({ schema, mapping, onMappingChange }) => {
  const { columns, sample_rows, column_stats } = schema;

  const handleSelectChange = (columnName, targetField) => {
    const newMapping = { ...mapping };

    // Clear other keys that point to this columnName
    Object.keys(newMapping).forEach((key) => {
      if (newMapping[key] === columnName) {
        newMapping[key] = '';
      }
    });

    if (targetField) {
      newMapping[targetField] = columnName;
    }

    onMappingChange(newMapping);
  };

  const getFieldForColumn = (columnName) => {
    return Object.keys(mapping).find((key) => mapping[key] === columnName) || '';
  };

  const fields = [
    { label: 'Unmapped', value: '' },
    { label: 'Feedback text (Mandatory)', value: 'text_column' },
    { label: 'Timestamp (Optional)', value: 'timestamp_column' },
    { label: 'Satisfaction rating (Optional)', value: 'rating_column' },
    { label: 'User Location (Optional)', value: 'location_column' },
    { label: 'Category tag (Optional)', value: 'category_column' },
    { label: 'Source channel (Optional)', value: 'source_column' },
    { label: 'User Identifier (Optional)', value: 'user_id_column' },
  ];

  return (
    <div className="space-y-8 animate-fade-slide-up">
      {/* Header */}
      <div className="space-y-1.5">
        <h3
          style={{
            fontFamily: 'var(--font-display)',
            fontSize: '1.375rem',
            fontWeight: 600,
            color: 'var(--charcoal)',
          }}
        >
          Schema Mapping
        </h3>
        <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--bronze)', lineHeight: 1.65 }}>
          Map your dataset columns to NeedMint system fields. You must assign exactly one column to{' '}
          <strong style={{ color: 'var(--charcoal)' }}>Feedback text</strong> to begin the discovery pipeline.
        </p>
      </div>

      {/* Column Mapping Table */}
      <div
        style={{
          border: '1px solid var(--border)',
          borderRadius: 'var(--radius-lg)',
          overflow: 'hidden',
          boxShadow: 'var(--shadow-sm)',
        }}
      >
        <div className="overflow-x-auto">
          <table className="min-w-full table-warm" style={{ borderCollapse: 'collapse' }}>
            <thead>
              <tr>
                <th style={{ textAlign: 'left' }}>Column Name</th>
                <th style={{ textAlign: 'left' }}>Data Type</th>
                <th style={{ textAlign: 'left' }}>Missing %</th>
                <th style={{ textAlign: 'right' }}>Mapping Assignment</th>
              </tr>
            </thead>
            <tbody>
              {columns.map((col) => {
                const stats = column_stats[col] || { type: 'unknown', missing_pct: 0 };
                const currentField = getFieldForColumn(col);
                const isTextColumn = currentField === 'text_column';

                return (
                  <tr
                    key={col}
                    style={{
                      background: isTextColumn ? 'rgba(39, 64, 58, 0.035)' : undefined,
                    }}
                  >
                    {/* Column name */}
                    <td>
                      <div className="flex items-center gap-2">
                        {isTextColumn && (
                          <span
                            className="flex-shrink-0 h-1.5 w-1.5 rounded-full"
                            style={{ background: 'var(--forest)' }}
                          />
                        )}
                        <span
                          style={{
                            fontFamily: 'var(--font-mono)',
                            fontSize: '0.8125rem',
                            fontWeight: 500,
                            color: isTextColumn ? 'var(--forest)' : 'var(--charcoal)',
                          }}
                        >
                          {col}
                        </span>
                      </div>
                    </td>

                    {/* Type */}
                    <td>
                      <span
                        style={{
                          fontFamily: 'var(--font-mono)',
                          fontSize: '0.75rem',
                          color: 'var(--bronze)',
                          textTransform: 'uppercase',
                          letterSpacing: '0.05em',
                        }}
                      >
                        {stats.type}
                      </span>
                    </td>

                    {/* Missing % */}
                    <td>
                      <span
                        style={{
                          fontFamily: 'var(--font-mono)',
                          fontSize: '0.8125rem',
                          color: parseFloat(stats.missing_pct) > 20 ? 'var(--error)' : 'var(--bronze)',
                        }}
                      >
                        {stats.missing_pct}%
                      </span>
                    </td>

                    {/* Mapping select */}
                    <td style={{ textAlign: 'right' }}>
                      <select
                        value={currentField}
                        onChange={(e) => handleSelectChange(col, e.target.value)}
                        id={`mapping-select-${col}`}
                        className="select-warm"
                        style={{
                          ...(isTextColumn
                            ? {
                                borderColor: 'rgba(39, 64, 58, 0.45)',
                                color: 'var(--forest)',
                                fontWeight: 600,
                                background: 'rgba(39, 64, 58, 0.05)',
                                boxShadow: '0 0 0 3px rgba(39, 64, 58, 0.08)',
                              }
                            : {}),
                        }}
                      >
                        {fields.map((f) => (
                          <option key={f.value} value={f.value}>
                            {f.label}
                          </option>
                        ))}
                      </select>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Dataset Sample Preview */}
      <div className="space-y-3">
        <div className="flex items-center gap-2">
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
            <rect x="1" y="1" width="12" height="12" rx="2" stroke="#8A7460" strokeWidth="1.2"/>
            <path d="M1 5h12M5 1v12" stroke="#8A7460" strokeWidth="1.2"/>
          </svg>
          <h4
            style={{
              fontFamily: 'var(--font-sans)',
              fontSize: '0.8125rem',
              fontWeight: 600,
              color: 'var(--bronze)',
              letterSpacing: '0.04em',
            }}
          >
            RAW DATA PREVIEW — FIRST 3 ROWS
          </h4>
        </div>
        <div
          style={{
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius-md)',
            overflow: 'hidden',
            background: 'rgba(248, 247, 242, 0.95)',
          }}
        >
          <div className="overflow-x-auto">
            <table
              className="min-w-full"
              style={{ borderCollapse: 'collapse', fontFamily: 'var(--font-mono)', fontSize: '0.75rem' }}
            >
              <thead>
                <tr style={{ background: 'rgba(214, 194, 154, 0.12)', borderBottom: '1px solid rgba(214,194,154,0.25)' }}>
                  {columns.map((col) => (
                    <th
                      key={col}
                      style={{
                        padding: '0.625rem 1rem',
                        textAlign: 'left',
                        color: 'var(--bronze)',
                        fontSize: '0.6875rem',
                        fontWeight: 600,
                        letterSpacing: '0.06em',
                        textTransform: 'uppercase',
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {sample_rows.slice(0, 3).map((row, idx) => (
                  <tr
                    key={idx}
                    style={{
                      borderBottom: idx < 2 ? '1px solid rgba(214, 194, 154, 0.15)' : 'none',
                    }}
                  >
                    {columns.map((col) => (
                      <td
                        key={col}
                        style={{
                          padding: '0.625rem 1rem',
                          maxWidth: '220px',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                          color: 'var(--charcoal-light)',
                        }}
                        title={String(row[col])}
                      >
                        {String(row[col])}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SchemaPreview;
