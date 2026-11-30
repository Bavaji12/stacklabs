import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import api from '../services/api';
import { StatusBadge, PriorityBadge } from '../components/Badges';

export default function ProjectDetailsPage() {
  const { projectId } = useParams();
  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get(`/projects/${projectId}`),
      api.get(`/tasks?project_id=${projectId}&page=1&page_size=50`),
    ])
      .then(([pRes, tRes]) => {
        setProject(pRes.data);
        setTasks(tRes.data.items);
      })
      .finally(() => setLoading(false));
  }, [projectId]);

  if (loading) return <div className="text-sm text-slate-500">Loading project details...</div>;
  if (!project) return <div className="text-sm text-rose-600">Project not found.</div>;

  return (
    <div className="space-y-6">
      <Link to="/projects" className="inline-flex items-center gap-1.5 text-sm text-slate-600 hover:text-slate-900">
        <ArrowLeft className="w-4 h-4" /> Back to Projects
      </Link>

      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">{project.name}</h1>
            <p className="mt-2 text-sm text-slate-600">{project.description || 'No description.'}</p>
          </div>
          <StatusBadge value={project.status} />
        </div>
        <div className="mt-4 flex flex-wrap gap-6 text-xs text-slate-500">
          <span>Manager: <strong className="text-slate-700">{project.manager?.full_name || `#${project.manager_id}`}</strong></span>
          <span>Start: <strong className="text-slate-700">{project.start_date || '—'}</strong></span>
          <span>End: <strong className="text-slate-700">{project.end_date || '—'}</strong></span>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h2 className="font-semibold text-slate-900">Project Tasks ({tasks.length})</h2>
        </div>
        {tasks.length === 0 ? (
          <p className="p-6 text-sm text-slate-500">No tasks in this project yet.</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {tasks.map((t) => (
              <Link key={t.id} to={`/tasks/${t.id}`} className="flex items-center justify-between px-5 py-3.5 hover:bg-slate-50">
                <div>
                  <p className="text-sm font-medium text-slate-900">{t.title}</p>
                  <p className="text-xs text-slate-500">Assignee: {t.assignee?.full_name || 'Unassigned'}</p>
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
