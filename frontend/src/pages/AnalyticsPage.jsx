import { useEffect, useState } from 'react';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts';
import { FolderKanban, CheckSquare, CheckCircle2, AlertTriangle } from 'lucide-react';
import api from '../services/api';
import { StatCard } from '../components/StatCard';

const COLORS = ['#6366f1', '#3b82f6', '#f59e0b', '#10b981', '#ef4444'];

export default function AnalyticsPage() {
  const [overview, setOverview] = useState(null);
  const [byStatus, setByStatus] = useState([]);
  const [byPriority, setByPriority] = useState([]);
  const [byEmployee, setByEmployee] = useState([]);
  const [performance, setPerformance] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get('/analytics/overview'),
      api.get('/analytics/tasks-by-status'),
      api.get('/analytics/tasks-by-priority'),
      api.get('/analytics/tasks-by-employee'),
      api.get('/analytics/employee-performance'),
    ])
      .then(([ov, st, pr, emp, perf]) => {
        setOverview(ov.data);
        setByStatus(st.data);
        setByPriority(pr.data);
        setByEmployee(emp.data);
        setPerformance(perf.data);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-sm text-slate-500">Loading analytics...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Analytics & Reports</h1>
        <p className="text-sm text-slate-500 mt-1">Real-time database metrics across projects and employees</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Total Projects" value={overview?.total_projects ?? 0} icon={FolderKanban} accent="indigo" />
        <StatCard title="Total Tasks" value={overview?.total_tasks ?? 0} icon={CheckSquare} accent="amber" />
        <StatCard title="Completed Tasks" value={overview?.completed_tasks ?? 0} icon={CheckCircle2} accent="emerald" />
        <StatCard title="Overdue Tasks" value={overview?.overdue_tasks ?? 0} icon={AlertTriangle} accent="rose" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5">
          <h2 className="font-semibold text-slate-900 mb-4">Tasks by Status</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={byStatus} dataKey="count" nameKey="status" cx="50%" cy="50%" outerRadius={85} label>
                  {byStatus.map((_, idx) => <Cell key={idx} fill={COLORS[idx % COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5">
          <h2 className="font-semibold text-slate-900 mb-4">Tasks by Priority</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={byPriority}>
                <XAxis dataKey="priority" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#6366f1" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-5">
        <h2 className="font-semibold text-slate-900 mb-4">Employee Workload</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byEmployee}>
              <XAxis dataKey="employee_name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Legend />
              <Bar dataKey="completed" name="Completed" fill="#10b981" radius={[4, 4, 0, 0]} />
              <Bar dataKey="in_progress" name="In Progress" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="overdue" name="Overdue" fill="#ef4444" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h2 className="font-semibold text-slate-900">Employee Completion Performance</h2>
        </div>
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 text-slate-600 border-b border-slate-200">
            <tr>
              <th className="px-5 py-3 font-medium">Employee</th>
              <th className="px-5 py-3 font-medium">Completed</th>
              <th className="px-5 py-3 font-medium">Total Assigned</th>
              <th className="px-5 py-3 font-medium">Completion Rate</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {performance.map((p) => (
              <tr key={p.employee_id}>
                <td className="px-5 py-3.5 font-medium text-slate-900">{p.employee_name}</td>
                <td className="px-5 py-3.5">{p.completed_tasks}</td>
                <td className="px-5 py-3.5">{p.total_tasks}</td>
                <td className="px-5 py-3.5 font-semibold text-indigo-600">{p.completion_rate}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
