import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FolderKanban, CheckSquare, CheckCircle2, AlertTriangle } from 'lucide-react';
import { StatCard } from '../components/StatCard';
import { StatusBadge, PriorityBadge } from '../components/Badges';
import api from '../services/api';

export default function ManagerDashboard() {
  const [overview, setOverview] = useState(null);
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get('/analytics/overview'),
      api.get('/projects?page=1&page_size=5'),
      api.get('/tasks?page=1&page_size=6'),
    ])
      .then(([ov, pr, tk]) => {
        setOverview(ov.data);
        setProjects(pr.data.items);
        setTasks(tk.data.items);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-sm text-slate-500">Loading manager dashboard...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Manager Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Track your projects, team assignments, and deadlines</p>
        </div>
        <Link to="/tasks" className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700">
          Manage Tasks
        </Link>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Active Projects" value={overview?.active_projects ?? 0} icon={FolderKanban} accent="indigo" />
        <StatCard title="Total Tasks" value={overview?.total_tasks ?? 0} icon={CheckSquare} accent="amber" />
        <StatCard title="Completed" value={overview?.completed_tasks ?? 0} icon={CheckCircle2} accent="emerald" />
        <StatCard title="Overdue" value={overview?.overdue_tasks ?? 0} icon={AlertTriangle} accent="rose" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
            <h2 className="font-semibold text-slate-900">My Projects</h2>
            <Link to="/projects" className="text-sm text-indigo-600 hover:underline">All projects</Link>
          </div>
          <div className="divide-y divide-slate-100">
            {projects.length === 0 ? (
              <p className="p-5 text-sm text-slate-500">No projects assigned yet.</p>
            ) : (
              projects.map((p) => (
                <Link key={p.id} to={`/projects/${p.id}`} className="flex items-center justify-between px-5 py-3.5 hover:bg-slate-50">
                  <span className="text-sm font-medium text-slate-900">{p.name}</span>
                  <StatusBadge value={p.status} />
                </Link>
              ))
            )}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
            <h2 className="font-semibold text-slate-900">Recent Tasks</h2>
            <Link to="/tasks" className="text-sm text-indigo-600 hover:underline">All tasks</Link>
          </div>
          <div className="divide-y divide-slate-100">
            {tasks.length === 0 ? (
              <p className="p-5 text-sm text-slate-500">No tasks found.</p>
            ) : (
              tasks.map((t) => (
                <Link key={t.id} to={`/tasks/${t.id}`} className="flex items-center justify-between px-5 py-3.5 hover:bg-slate-50">
                  <div>
                    <p className="text-sm font-medium text-slate-900">{t.title}</p>
                    {t.is_overdue && <span className="text-xs font-medium text-rose-600">Overdue</span>}
                  </div>
                  <div className="flex items-center gap-2">
                    <PriorityBadge value={t.priority} />
                    <StatusBadge value={t.status} />
                  </div>
                </Link>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
