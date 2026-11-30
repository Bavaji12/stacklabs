import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Search } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { StatusBadge, PriorityBadge } from '../components/Badges';

export default function TaskManagementPage() {
  const { user } = useAuth();
  const { addToast } = useToast();
  const [tasks, setTasks] = useState([]);
  const [projects, setProjects] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({
    title: '',
    description: '',
    project_id: '',
    assignee_id: '',
    priority: 'MEDIUM',
    deadline: '',
  });

  const canCreate = user?.role === 'ADMIN' || user?.role === 'MANAGER';

  const loadTasks = () => {
    setLoading(true);
    const params = new URLSearchParams({ page: '1', page_size: '50' });
    if (search) params.set('search', search);
    if (statusFilter) params.set('status', statusFilter);
    api.get(`/tasks?${params.toString()}`)
      .then((res) => setTasks(res.data.items))
      .finally(() => setLoading(false));
  };

  useEffect(() => { loadTasks(); }, [search, statusFilter]);

  useEffect(() => {
    if (canCreate) {
      api.get('/projects?page=1&page_size=50').then((r) => {
        setProjects(r.data.items);
        if (r.data.items[0]) setForm((f) => ({ ...f, project_id: r.data.items[0].id }));
      });
      api.get('/users?role=EMPLOYEE&page=1&page_size=50').then((r) => setEmployees(r.data.items)).catch(() => {});
    }
  }, [canCreate]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.post('/tasks', {
        title: form.title,
        description: form.description || null,
        project_id: Number(form.project_id),
        assignee_id: form.assignee_id ? Number(form.assignee_id) : null,
        priority: form.priority,
        deadline: form.deadline ? new Date(form.deadline).toISOString() : null,
      });
      addToast('Task created and assigned', 'success');
      setShowCreate(false);
      setForm({ title: '', description: '', project_id: projects[0]?.id || '', assignee_id: '', priority: 'MEDIUM', deadline: '' });
      loadTasks();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Failed to create task', 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Tasks</h1>
          <p className="text-sm text-slate-500 mt-1">Track progress, deadlines, and priorities</p>
        </div>
        {canCreate && (
          <button
            onClick={() => setShowCreate(true)}
            className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 flex items-center gap-2"
          >
            <Plus className="w-4 h-4" /> New Task
          </button>
        )}
      </div>

      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[220px] max-w-sm">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search tasks..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3.5 py-2 rounded-lg border border-slate-300 text-sm bg-white"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3.5 py-2 rounded-lg border border-slate-300 text-sm bg-white"
        >
          <option value="">All Statuses</option>
          <option value="TODO">TODO</option>
          <option value="IN_PROGRESS">IN PROGRESS</option>
          <option value="REVIEW">REVIEW</option>
          <option value="COMPLETED">COMPLETED</option>
        </select>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 text-slate-600 border-b border-slate-200">
            <tr>
              <th className="px-5 py-3 font-medium">Title</th>
              <th className="px-5 py-3 font-medium">Assignee</th>
              <th className="px-5 py-3 font-medium">Priority</th>
              <th className="px-5 py-3 font-medium">Status</th>
              <th className="px-5 py-3 font-medium">Deadline</th>
              <th className="px-5 py-3 font-medium">Ver</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {loading ? (
              <tr><td colSpan="6" className="p-6 text-slate-500">Loading tasks...</td></tr>
            ) : tasks.length === 0 ? (
              <tr><td colSpan="6" className="p-6 text-slate-500">No tasks match your filters.</td></tr>
            ) : tasks.map((t) => (
              <tr key={t.id} className="hover:bg-slate-50">
                <td className="px-5 py-3.5">
                  <Link to={`/tasks/${t.id}`} className="font-medium text-slate-900 hover:text-indigo-600">
                    {t.title}
                  </Link>
                  {t.is_overdue && (
                    <span className="ml-2 px-2 py-0.5 text-xs rounded-full bg-rose-50 text-rose-700 font-medium">Overdue</span>
                  )}
                </td>
                <td className="px-5 py-3.5 text-slate-600">{t.assignee?.full_name || 'Unassigned'}</td>
                <td className="px-5 py-3.5"><PriorityBadge value={t.priority} /></td>
                <td className="px-5 py-3.5"><StatusBadge value={t.status} /></td>
                <td className="px-5 py-3.5 text-slate-500">{t.deadline ? new Date(t.deadline).toLocaleDateString() : '—'}</td>
                <td className="px-5 py-3.5 text-slate-400">v{t.version}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showCreate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <form onSubmit={handleCreate} className="bg-white rounded-xl max-w-md w-full p-6 space-y-4 shadow-xl">
            <h3 className="text-lg font-semibold text-slate-900">Create Task</h3>
            <input required placeholder="Task Title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <textarea placeholder="Description" rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <select required value={form.project_id} onChange={(e) => setForm({ ...form, project_id: e.target.value })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm">
              {projects.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
            <select value={form.assignee_id} onChange={(e) => setForm({ ...form, assignee_id: e.target.value })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm">
              <option value="">Unassigned</option>
              {employees.map((e) => <option key={e.id} value={e.id}>{e.full_name}</option>)}
            </select>
            <div className="grid grid-cols-2 gap-3">
              <select value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })} className="px-3 py-2 rounded-lg border border-slate-300 text-sm">
                <option value="LOW">LOW</option>
                <option value="MEDIUM">MEDIUM</option>
                <option value="HIGH">HIGH</option>
                <option value="CRITICAL">CRITICAL</option>
              </select>
              <input type="datetime-local" value={form.deadline} onChange={(e) => setForm({ ...form, deadline: e.target.value })} className="px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" onClick={() => setShowCreate(false)} className="px-4 py-2 rounded-lg border border-slate-300 text-sm">Cancel</button>
              <button type="submit" className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium">Create Task</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
