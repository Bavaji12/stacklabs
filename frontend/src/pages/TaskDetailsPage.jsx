import { useEffect, useState, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, RefreshCw, AlertTriangle } from 'lucide-react';
import api from '../services/api';
import { useToast } from '../context/ToastContext';
import { StatusBadge, PriorityBadge } from '../components/Badges';

export default function TaskDetailsPage() {
  const { taskId } = useParams();
  const { addToast } = useToast();
  const [task, setTask] = useState(null);
  const [activity, setActivity] = useState([]);
  const [status, setStatus] = useState('TODO');
  const [conflict, setConflict] = useState(false);
  const [loading, setLoading] = useState(true);

  const loadTask = useCallback(() => {
    setLoading(true);
    setConflict(false);
    Promise.all([
      api.get(`/tasks/${taskId}`),
      api.get(`/tasks/${taskId}/activity`),
    ])
      .then(([tRes, aRes]) => {
        setTask(tRes.data);
        setStatus(tRes.data.status);
        setActivity(aRes.data.items);
      })
      .finally(() => setLoading(false));
  }, [taskId]);

  useEffect(() => { loadTask(); }, [loadTask]);

  const handleStatusUpdate = async () => {
    try {
      const res = await api.patch(`/tasks/${taskId}/status`, {
        status,
        version: task.version,
      });
      setTask(res.data);
      setConflict(false);
      addToast('Task status updated', 'success');
      const aRes = await api.get(`/tasks/${taskId}/activity`);
      setActivity(aRes.data.items);
    } catch (err) {
      if (err.response?.status === 409) {
        setConflict(true);
        addToast('Conflict: Task was modified by another user. Please refresh.', 'error');
      } else {
        addToast(err.response?.data?.detail || 'Update failed', 'error');
      }
    }
  };

  if (loading) return <div className="text-sm text-slate-500">Loading task...</div>;
  if (!task) return <div className="text-sm text-rose-600">Task not found.</div>;

  return (
    <div className="space-y-6 max-w-4xl">
      <Link to="/tasks" className="inline-flex items-center gap-1.5 text-sm text-slate-600 hover:text-slate-900">
        <ArrowLeft className="w-4 h-4" /> Back to Tasks
      </Link>

      {conflict && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 flex items-center justify-between gap-4">
          <div className="flex items-center gap-2.5 text-rose-800 text-sm">
            <AlertTriangle className="w-5 h-5 shrink-0" />
            <span>
              <strong>Version Conflict (HTTP 409):</strong> This task was modified by another user. Refresh to get the latest version before saving.
            </span>
          </div>
          <button
            onClick={loadTask}
            className="px-3 py-1.5 rounded-lg bg-rose-600 text-white text-xs font-medium flex items-center gap-1.5 shrink-0"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Refresh Task
          </button>
        </div>
      )}

      <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">{task.title}</h1>
            <p className="mt-2 text-sm text-slate-600">{task.description || 'No description.'}</p>
          </div>
          <div className="flex items-center gap-2">
            <PriorityBadge value={task.priority} />
            <StatusBadge value={task.status} />
            <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-600">v{task.version}</span>
          </div>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-3 border-t border-slate-100 text-xs">
          <div><span className="text-slate-400 block">Assignee</span><strong className="text-slate-800">{task.assignee?.full_name || 'Unassigned'}</strong></div>
          <div><span className="text-slate-400 block">Deadline</span><strong className="text-slate-800">{task.deadline ? new Date(task.deadline).toLocaleString() : '—'}</strong></div>
          <div><span className="text-slate-400 block">Overdue</span><strong className={task.is_overdue ? 'text-rose-600' : 'text-emerald-600'}>{task.is_overdue ? 'Yes' : 'No'}</strong></div>
          <div><span className="text-slate-400 block">Completed At</span><strong className="text-slate-800">{task.completed_at ? new Date(task.completed_at).toLocaleString() : '—'}</strong></div>
        </div>

        <div className="pt-4 border-t border-slate-100 flex flex-wrap items-center gap-3">
          <label className="text-sm font-medium text-slate-700">Update Status:</label>
          <select value={status} onChange={(e) => setStatus(e.target.value)} className="px-3 py-2 rounded-lg border border-slate-300 text-sm">
            <option value="TODO">TODO</option>
            <option value="IN_PROGRESS">IN_PROGRESS</option>
            <option value="REVIEW">REVIEW</option>
            <option value="COMPLETED">COMPLETED</option>
          </select>
          <button
            onClick={handleStatusUpdate}
            className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
          >
            Save Status
          </button>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h2 className="font-semibold text-slate-900">Task Activity History</h2>
        </div>
        {activity.length === 0 ? (
          <p className="p-5 text-sm text-slate-500">No activity recorded yet.</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {activity.map((a) => (
              <div key={a.id} className="px-5 py-3.5 text-sm flex items-center justify-between">
                <div>
                  <span className="font-medium text-slate-900">{a.action}</span>
                  <p className="text-xs text-slate-600 mt-0.5">{a.description}</p>
                </div>
                <span className="text-xs text-slate-400">{new Date(a.created_at).toLocaleString()}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
