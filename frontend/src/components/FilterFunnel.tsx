'use client';

import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface FilterFunnelProps {
  funnel: {
    total_nodes: number;
    after_bfs: number;
    after_zone2: number;
    after_check1: number;
    after_check2: number;
    after_check3: number;
    after_check4: number;
    after_check5: number;
  };
}

export default function FilterFunnel({ funnel }: FilterFunnelProps) {
  const stages = [
    { stage: 'Total Nodes', count: funnel.total_nodes, color: '#cbd5e1' },
    { stage: 'After BFS', count: funnel.after_bfs, color: '#93c5fd' },
    { stage: 'Zone 2', count: funnel.after_zone2, color: '#7dd3fc' },
    { stage: '1: Isolation', count: funnel.after_check1, color: '#38bdf8' },
    { stage: '2: Compliance', count: funnel.after_check2, color: '#0ea5e9' },
    { stage: '3: Permission', count: funnel.after_check3, color: '#0284c7' },
    { stage: '4: Temporal', count: funnel.after_check4, color: '#0369a1' },
    { stage: '5: Final', count: funnel.after_check5, color: '#0f172a' },
  ];

  return (
    <div className="space-y-8">
      {/* Funnel Visualization */}
      <div className="w-full overflow-x-auto bg-slate-50/50 border border-slate-100 rounded-2xl p-6">
        <ResponsiveContainer width="100%" height={320}>
          <BarChart data={stages} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
            <XAxis dataKey="stage" axisLine={false} tickLine={false} angle={-35} textAnchor="end" height={80} tick={{ fill: '#64748b', fontSize: 13, fontWeight: 500 }} />
            <YAxis axisLine={false} tickLine={false} tick={{ fill: '#64748b', fontSize: 13 }} />
            <Tooltip 
              cursor={{ fill: '#f1f5f9' }} 
              contentStyle={{ borderRadius: '12px', border: '1px solid #e2e8f0', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)', fontWeight: 600 }}
            />
            <Bar dataKey="count" fill="#3b82f6" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Table View */}
      <div className="overflow-hidden ring-1 ring-slate-200 rounded-2xl shadow-sm">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-slate-50/80 backdrop-blur">
            <tr>
              <th className="px-6 py-4 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">
                Stage
              </th>
              <th className="px-6 py-4 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">
                Count
              </th>
              <th className="px-6 py-4 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">
                Excluded
              </th>
              <th className="px-6 py-4 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">
                % Remaining
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-slate-100">
            {stages.map((stage, idx) => {
              const prevCount = idx === 0 ? funnel.total_nodes : stages[idx - 1].count;
              const excluded = Math.max(0, prevCount - stage.count);
              const percentRemaining = prevCount > 0 ? ((stage.count / prevCount) * 100).toFixed(1) : '0';

              return (
                <tr key={stage.stage} className="hover:bg-slate-50/80 transition-colors">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-semibold text-slate-700">
                    {stage.stage}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-bold text-indigo-600">
                    {stage.count}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-rose-500">
                    {excluded > 0 ? `-${excluded}` : '0'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-500">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-800">{percentRemaining}%</span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Key Insights */}
      <div className="bg-gradient-to-br from-indigo-50 to-blue-50/50 border border-indigo-100 rounded-2xl p-6">
        <h3 className="font-bold text-indigo-900 mb-3 flex items-center gap-2">
          <svg className="w-5 h-5 text-indigo-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Architectural Insights
        </h3>
        <ul className="text-sm text-indigo-800 space-y-2 font-medium">
          <li className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-indigo-400"></span> <strong>BFS Reach:</strong> {funnel.after_bfs} nodes ({((funnel.after_bfs / funnel.total_nodes) * 100).toFixed(1)}% of total)
          </li>
          <li className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-indigo-400"></span> <strong>Zone 2 Injected:</strong> {funnel.after_zone2 - funnel.after_bfs} mandatory constraints added
          </li>
          <li className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-indigo-400"></span> <strong>Compliance Filtered:</strong> {Math.max(0, funnel.after_check1 - funnel.after_check2)} restricted nodes explicitly excluded
          </li>
          <li className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-indigo-400"></span> <strong>Final Candidate Set:</strong> {funnel.after_check5} nodes highly optimized for Context Injection
          </li>
        </ul>
      </div>
    </div>
  );
}
