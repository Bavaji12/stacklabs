import { useEffect, useState } from 'react';
import { Bell, CheckCheck } from 'lucide-react';
import api from '../services/api';
import { useToast } from '../context/ToastContext';

export default function NotificationsPage() {
  const { addToast } = useToast();
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api.get('/notifications?page=1&page_size=50')
      .then((res) => setItems(res.data.items))
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, []);

  const markRead = async (id) => {
    await api.patch(`/notifications/${id}/read`);
    load();
  };

  const markAllRead = async () => {
    await api.patch('/notifications/read-all');
    addToast('All notifications marked as read', 'success');
    load();
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Notifications</h1>
          <p className="text-sm text-slate-500 mt-1">Task assignments and overdue alerts</p>
        </div>
        <button
          onClick={markAllRead}
          className="px-4 py-2 rounded-lg bg-white border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 flex items-center gap-2"
        >
          <CheckCheck className="w-4 h-4" /> Mark All Read
        </button>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
        {loading ? (
          <p className="p-6 text-sm text-slate-500">Loading notifications...</p>
        ) : items.length === 0 ? (
          <p className="p-8 text-center text-sm text-slate-500">You have no notifications.</p>
        ) : items.map((n) => (
          <div key={n.id} className={`p-5 flex items-start justify-between gap-4 ${!n.is_read ? 'bg-indigo-50/40' : ''}`}>
            <div className="flex items-start gap-3">
              <Bell className={`w-5 h-5 mt-0.5 ${!n.is_read ? 'text-indigo-600' : 'text-slate-400'}`} />
              <div>
                <p className="text-sm font-semibold text-slate-900">{n.title}</p>
                <p className="text-sm text-slate-600 mt-0.5">{n.message}</p>
                <p className="text-xs text-slate-400 mt-1">{new Date(n.created_at).toLocaleString()}</p>
              </div>
            </div>
            {!n.is_read && (
              <button onClick={() => markRead(n.id)} className="text-xs font-medium text-indigo-600 hover:underline shrink-0">
                Mark read
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
