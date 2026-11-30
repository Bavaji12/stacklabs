import { useAuth } from '../context/AuthContext';

export default function ProfilePage() {
  const { user } = useAuth();

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">My Profile</h1>
        <p className="text-sm text-slate-500 mt-1">Your account details and role permissions</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center text-xl font-bold">
            {user?.full_name?.[0]?.toUpperCase()}
          </div>
          <div>
            <h2 className="text-lg font-semibold text-slate-900">{user?.full_name}</h2>
            <p className="text-sm text-slate-500">{user?.email}</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4 pt-4 border-t border-slate-100 text-sm">
          <div>
            <span className="text-slate-400 block text-xs">Role</span>
            <span className="font-medium text-slate-900">{user?.role}</span>
          </div>
          <div>
            <span className="text-slate-400 block text-xs">Account Status</span>
            <span className="font-medium text-emerald-600">{user?.is_active ? 'Active' : 'Inactive'}</span>
          </div>
          <div>
            <span className="text-slate-400 block text-xs">Member Since</span>
            <span className="font-medium text-slate-900">{user?.created_at ? new Date(user.created_at).toLocaleDateString() : '—'}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
