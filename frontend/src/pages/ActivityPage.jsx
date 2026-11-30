import { useEffect, useState } from 'react';
import { Activity } from 'lucide-react';
import api from '../services/api';

export default function ActivityPage() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/activity?page=1&page_size=50')
      .then((res) => setLogs(res.data.items))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Activity History</h1>
        <p className="text-sm text-slate-500 mt-1">Audit trail of task updates, assignments, and system alerts</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
        {loading ? (
          <p className="p-6 text-sm text-slate-500">Loading activity logs...</p>
        ) : logs.length === 0 ? (
          <p className="p-8 text-center text-sm text-slate-500">No activity logs found.</p>
        ) : logs.map((l) => (
          <div key={l.id} className="px-5 py-4 flex items-start justify-between gap-4">
            <div className="flex items-start gap-3">
              <Activity className="w-4 h-4 text-indigo-500 mt-1 shrink-0" />
              <div>
                <span className="inline-block px-2 py-0.5 rounded text-xs font-medium bg-slate-100 text-slate-700">
                  {l.action}
                </span>
                <p className="text-sm text-slate-800 mt-1">{l.description}</p>
              </div>
            </div>
            <span className="text-xs text-slate-400 shrink-0">{new Date(l.created_at).toLocaleString()}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
