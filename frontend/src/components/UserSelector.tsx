'use client';

interface UserSelectorProps {
  users: Array<{
    id: string;
    name: string;
    role: string;
    department: string;
    ceiling_level: number;
  }>;
  selectedUser: string | null;
  onUserChange: (userId: string) => void;
}

export default function UserSelector({
  users,
  selectedUser,
  onUserChange,
}: UserSelectorProps) {
  return (
    <select
      value={selectedUser || ''}
      onChange={(e) => onUserChange(e.target.value)}
      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
    >
      <option value="">Select a user...</option>
      {users.map((user) => (
        <option key={user.id} value={user.id}>
          {user.name} — {user.role} ({user.department}, L{user.ceiling_level})
        </option>
      ))}
    </select>
  );
}
