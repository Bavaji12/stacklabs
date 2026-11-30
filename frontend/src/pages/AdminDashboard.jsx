import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FolderKanban, CheckSquare, AlertTriangle, CheckCircle2, Clock } from 'lucide-react';
import { StatCard } from '../components/StatCard';
import { StatusBadge, PriorityBadge } from '../components/Badges';
import api from '../services/api';

export default function AdminDashboard() {
  const [overview, setOverview] = useState(null);
  const [overdue, setOverdue] = useState([]);
  const [apiOffline, setApiOffline] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.get('/analytics/overview'), api.get('/analytics/overdue-tasks')])
      .then(([ovRes, odRes]) => {
        setOverview(ovRes.data);
        setOverdue(odRes.data);
        setApiOffline(false);
      })
      .catch(() => {
        setApiOffline(true);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-sm text-slate-500">Loading dashboard...</div>;

  return (
    <div className="space-y-6">
      {apiOffline && (
        <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 text-sm">
          Backend API is not reachable at <code className="font-mono">{import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api'}</code>. Start the backend server or configure <code className="font-mono">VITE_API_BASE_URL</code> to load live database metrics.
        </div>
      )}

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Organization-wide projects, tasks, and user health</p>
        </div>
        <div className="flex gap-2">
          <Link to="/users" className="px-4 py-2 rounded-lg bg-white border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50">
            Manage Users
          </Link>
          <Link to="/analytics" className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700">
            Full Analytics
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Total Projects" value={overview?.total_projects ?? 0} subtitle={`${overview?.active_projects ?? 0} active`} icon={FolderKanban} accent="indigo" />
        <StatCard title="Total Tasks" value={overview?.total_tasks ?? 0} subtitle={`${overview?.pending_tasks ?? 0} pending`} icon={CheckSquare} accent="amber" />
        <StatCard title="Completed Tasks" value={overview?.completed_tasks ?? 0} icon={CheckCircle2} accent="emerald" />
        <StatCard title="Overdue Tasks" value={overview?.overdue_tasks ?? 0} subtitle={`${overview?.active_employees ?? 0} active employees`} icon={AlertTriangle} accent="rose" />
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
          <h2 className="font-semibold text-slate-900 flex items-center gap-2">
            <Clock className="w-4 h-4 text-rose-500" />
            Overdue Tasks ({overdue.length})
          </h2>
          <Link to="/tasks" className="text-sm text-indigo-600 hover:underline">View all tasks</Link>
        </div>
        {overdue.length === 0 ? (
          <p className="p-6 text-sm text-slate-500">No overdue tasks right now.</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {overdue.map((t) => (
              <Link key={t.id} to={`/tasks/${t.id}`} className="flex items-center justify-between px-5 py-3.5 hover:bg-slate-50">
                <div>
                  <p className="text-sm font-medium text-slate-900">{t.title}</p>
                  <p className="text-xs text-slate-500">Deadline: {t.deadline ? new Date(t.deadline).toLocaleDateString() : '—'}</p>
                </div>
                <div className="flex items-center gap-2">
                  <PriorityBadge value={t.priority} />
                  <StatusBadge value={t.status} />
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
