import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CheckSquare, CheckCircle2, Clock, AlertTriangle } from 'lucide-react';
import { StatCard } from '../components/StatCard';
import { StatusBadge, PriorityBadge } from '../components/Badges';
import api from '../services/api';

export default function EmployeeDashboard() {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/tasks?page=1&page_size=50')
      .then((res) => setTasks(res.data.items))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-sm text-slate-500">Loading your tasks...</div>;

  const completed = tasks.filter((t) => t.status === 'COMPLETED').length;
  const inProgress = tasks.filter((t) => t.status === 'IN_PROGRESS').length;
  const overdue = tasks.filter((t) => t.is_overdue).length;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">My Workspace</h1>
        <p className="text-sm text-slate-500 mt-1">Your assigned tasks, deadlines, and progress</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Assigned Tasks" value={tasks.length} icon={CheckSquare} accent="indigo" />
        <StatCard title="In Progress" value={inProgress} icon={Clock} accent="amber" />
        <StatCard title="Completed" value={completed} icon={CheckCircle2} accent="emerald" />
        <StatCard title="Overdue" value={overdue} icon={AlertTriangle} accent="rose" />
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
          <h2 className="font-semibold text-slate-900">Assigned Tasks</h2>
          <Link to="/tasks" className="text-sm text-indigo-600 hover:underline">Open Task Board</Link>
        </div>
        {tasks.length === 0 ? (
          <p className="p-6 text-sm text-slate-500">You have no assigned tasks.</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {tasks.map((t) => (
              <Link key={t.id} to={`/tasks/${t.id}`} className="flex items-center justify-between px-5 py-3.5 hover:bg-slate-50">
                <div>
                  <p className="text-sm font-medium text-slate-900">{t.title}</p>
                  <p className="text-xs text-slate-500">
                    Due: {t.deadline ? new Date(t.deadline).toLocaleDateString() : 'No deadline'}
                    {t.is_overdue && <span className="ml-2 text-rose-600 font-semibold">• Overdue</span>}
                  </p>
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
