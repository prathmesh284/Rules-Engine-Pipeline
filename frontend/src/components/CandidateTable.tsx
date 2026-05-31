'use client';

interface CandidateNode {
  id: string;
  title: string;
  type: string;
  importance: number;
  zone: number;
  distance_from_entry: number;
  compression_hint: string;
  department: string | null;
  content?: string;
}

interface CandidateTableProps {
  candidates: CandidateNode[];
}

const getTypeColor = (type: string) => {
  switch (type) {
    case 'CONSTRAINT':
      return 'bg-red-100 text-red-800';
    case 'DECISION':
      return 'bg-blue-100 text-blue-800';
    case 'ANTI_PATTERN':
      return 'bg-orange-100 text-orange-800';
    case 'FACT':
      return 'bg-green-100 text-green-800';
    default:
      return 'bg-gray-100 text-gray-800';
  }
};

const getZoneName = (zone: number) => {
  switch (zone) {
    case 1:
      return 'Addressed';
    case 2:
      return 'Global';
    case 3:
      return 'Floating';
    default:
      return 'Unknown';
  }
};

export default function CandidateTable({ candidates }: CandidateTableProps) {
  if (candidates.length === 0) {
    return <p className="text-gray-500">No candidates to display</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Title
            </th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Type
            </th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Importance
            </th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Zone
            </th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Distance
            </th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Compression
            </th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Dept
            </th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {candidates.map((candidate, idx) => (
            <tr key={candidate.id} className="hover:bg-gray-50">
              <td className="px-6 py-4 text-sm font-medium text-gray-900">
                <div className="max-w-xs">
                  <div className="font-semibold">{candidate.title}</div>
                  <div className="text-xs text-gray-500 mt-1">{candidate.id}</div>
                </div>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm">
                <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getTypeColor(candidate.type)}`}>
                  {candidate.type}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm font-semibold text-gray-900">
                <div className="flex items-center">
                  <div className="w-16 bg-gray-200 rounded-full h-2 mr-2">
                    <div
                      className="bg-blue-600 h-2 rounded-full"
                      style={{ width: `${candidate.importance * 100}%` }}
                    ></div>
                  </div>
                  {(candidate.importance * 100).toFixed(0)}%
                </div>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                {getZoneName(candidate.zone)}
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm text-center">
                <span className="inline-flex items-center justify-center w-6 h-6 rounded-full bg-indigo-100 text-indigo-700 font-semibold">
                  {candidate.distance_from_entry}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm">
                <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs">
                  {candidate.compression_hint}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                {candidate.department || '-'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
