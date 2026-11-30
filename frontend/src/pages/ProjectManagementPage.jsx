import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Archive } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { StatusBadge } from '../components/Badges';

export default function ProjectManagementPage() {
  const { user } = useAuth();
  const { addToast } = useToast();
  const [projects, setProjects] = useState([]);
  const [managers, setManagers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ name: '', description: '', manager_id: user?.id || '' });

  const canManage = user?.role === 'ADMIN' || user?.role === 'MANAGER';

  const loadData = () => {
    setLoading(true);
    api.get('/projects?page=1&page_size=50')
      .then((res) => setProjects(res.data.items))
      .finally(() => setLoading(false));
    if (canManage) {
      api.get('/users?role=MANAGER&page=1&page_size=50')
        .then((res) => setManagers(res.data.items))
        .catch(() => {});
    }
  };

  useEffect(() => { loadData(); }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.post('/projects', {
        ...form,
        manager_id: Number(form.manager_id || user.id),
      });
      addToast('Project created', 'success');
      setShowCreate(false);
      setForm({ name: '', description: '', manager_id: user?.id || '' });
      loadData();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Failed to create project', 'error');
    }
  };

  const handleArchive = async (id) => {
    try {
      await api.patch(`/projects/${id}/archive`);
      addToast('Project archived', 'info');
      loadData();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Failed to archive project', 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Projects</h1>
          <p className="text-sm text-slate-500 mt-1">Manage internal projects and project managers</p>
        </div>
        {canManage && (
          <button
            onClick={() => setShowCreate(true)}
            className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 flex items-center gap-2"
          >
            <Plus className="w-4 h-4" /> New Project
          </button>
        )}
      </div>

      {loading ? (
        <div className="text-sm text-slate-500">Loading projects...</div>
      ) : projects.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
          No projects found.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {projects.map((p) => (
            <div key={p.id} className="bg-white rounded-xl border border-slate-200 p-5 flex flex-col justify-between">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <Link to={`/projects/${p.id}`} className="font-semibold text-slate-900 hover:text-indigo-600">
                    {p.name}
                  </Link>
                  <StatusBadge value={p.status} />
                </div>
                <p className="mt-2 text-sm text-slate-600 line-clamp-2">{p.description || 'No description provided.'}</p>
              </div>
              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                <span>Manager: {p.manager?.full_name || `#${p.manager_id}`}</span>
                {canManage && p.status !== 'ARCHIVED' && (
                  <button
                    onClick={() => handleArchive(p.id)}
                    className="inline-flex items-center gap-1 text-slate-600 hover:text-rose-600"
                  >
                    <Archive className="w-3.5 h-3.5" /> Archive
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {showCreate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <form onSubmit={handleCreate} className="bg-white rounded-xl max-w-md w-full p-6 space-y-4 shadow-xl">
            <h3 className="text-lg font-semibold text-slate-900">Create Project</h3>
            <input required placeholder="Project Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <textarea placeholder="Description" rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            {managers.length > 0 && (
              <select value={form.manager_id} onChange={(e) => setForm({ ...form, manager_id: e.target.value })} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm">
                {managers.map((m) => (
                  <option key={m.id} value={m.id}>{m.full_name}</option>
                ))}
              </select>
            )}
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" onClick={() => setShowCreate(false)} className="px-4 py-2 rounded-lg border border-slate-300 text-sm">Cancel</button>
              <button type="submit" className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium">Create</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
