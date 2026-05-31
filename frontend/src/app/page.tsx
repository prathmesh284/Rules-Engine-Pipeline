'use client';

import React, { useState, useEffect } from 'react';
import axios from 'axios';
import FilterFunnel from '@/components/FilterFunnel';
import CandidateTable from '@/components/CandidateTable';
import UserSelector from '@/components/UserSelector';

const API_URL = 'http://localhost:8000';

interface User {
  id: string;
  name: string;
  role: string;
  department: string;
  ceiling_level: number;
}

interface PipelineResult {
  user_name: string;
  user_role: string;
  ceiling_level: number;
  candidate_count: number;
  pipeline_timing: Record<string, number>;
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
  candidate_set: Array<{
    id: string;
    title: string;
    type: string;
    importance: number;
    zone: number;
    distance_from_entry: number;
    compression_hint: string;
    department: string | null;
    content?: string;
  }>;
}

function getErrorMessage(error: unknown) {
  if (axios.isAxiosError(error)) {
    return error.response?.data?.detail || error.message || 'An unexpected API error occurred';
  }

  if (error instanceof Error) {
    return error.message;
  }

  return String(error);
}

export default function Home() {
  const [users, setUsers] = useState<User[]>([]);
  const [selectedUser, setSelectedUser] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [pipelineResult, setPipelineResult] = useState<PipelineResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Load users on mount
  useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    try {
      const response = await axios.get(`${API_URL}/users?org_id=supra`);
      setUsers(response.data.users);
      if (response.data.users.length > 0) {
        setSelectedUser(response.data.users[0].id);
      }
    } catch (err) {
      setError(`Failed to load users: ${getErrorMessage(err)}`);
    }
  };

  const runPipeline = async () => {
    if (!selectedUser) {
      setError('Please select a user');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${API_URL}/pipeline/run`, {
        user_id: selectedUser,
        org_id: 'supra',
      });
      setPipelineResult(response.data);
    } catch (err) {
      setError(`Pipeline error: ${getErrorMessage(err)}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-slate-50 via-slate-100 to-indigo-50/50 pb-12">
      {/* Header */}
      <header className="bg-white/70 backdrop-blur-xl border-b border-slate-200/50 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-5 sm:px-6 lg:px-8 flex items-baseline gap-4">
          <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
            BRAHMO Rules Engine
          </h1>
          <p className="text-sm font-medium text-slate-500 hidden sm:block">
            BFS Traversal + 5-Check Filter Pipeline
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-10 sm:px-6 lg:px-8 space-y-8 relative">
        {/* Control Panel */}
        <div className="bg-white/80 backdrop-blur-md rounded-2xl shadow-glass border border-slate-200/60 p-6 md:p-8">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-2">
                Select User
              </label>
              <UserSelector
                users={users}
                selectedUser={selectedUser}
                onUserChange={(userId) => setSelectedUser(userId)}
              />
            </div>

            <button
              onClick={runPipeline}
              disabled={loading || !selectedUser}
              className={`w-full px-6 py-4 rounded-xl font-bold text-lg shadow-md transition-all flex items-center justify-center gap-3 ${
                loading || !selectedUser
                  ? 'bg-slate-200 text-slate-400 cursor-not-allowed shadow-none'
                  : 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white hover:from-blue-700 hover:to-indigo-700 hover:shadow-lg hover:-translate-y-0.5 active:translate-y-0'
              }`}
            >
              {loading && (
                <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
              )}
              {loading ? 'Running Analysis...' : 'Run Pipeline'}
            </button>

            {error && (
              <div className="p-4 bg-red-50/80 backdrop-blur border border-red-200 rounded-xl text-red-700 text-sm font-medium">
                {error}
              </div>
            )}
          </div>
        </div>

        {/* Results */}
        {pipelineResult && (
          <div className="space-y-8">
            {/* Summary */}
            <div className="bg-white rounded-2xl shadow-glass border border-slate-200/60 p-6 md:p-8">
              <h2 className="text-xl font-bold text-slate-800 mb-6 flex items-center gap-2">
                <span className="w-2 h-6 bg-indigo-500 rounded-full inline-block"></span>
                Pipeline Results
              </h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                <div className="bg-gradient-to-br from-slate-50 to-blue-50 border border-blue-100 p-5 rounded-2xl hover:shadow-md transition-shadow">
                  <div className="text-sm font-medium text-slate-500 mb-1">User</div>
                  <div className="font-bold text-lg text-slate-800 truncate">{pipelineResult.user_name}</div>
                </div>
                <div className="bg-gradient-to-br from-slate-50 to-blue-50 border border-blue-100 p-5 rounded-2xl hover:shadow-md transition-shadow">
                  <div className="text-sm font-medium text-slate-500 mb-1">Role</div>
                  <div className="font-bold text-lg text-slate-800">{pipelineResult.user_role}</div>
                </div>
                <div className="bg-gradient-to-br from-slate-50 to-indigo-50 border border-indigo-100 p-5 rounded-2xl hover:shadow-md transition-shadow">
                  <div className="text-sm font-medium text-slate-500 mb-1">Ceiling Level</div>
                  <div className="font-bold text-lg text-indigo-700">Level {pipelineResult.ceiling_level}</div>
                </div>
                <div className="bg-gradient-to-br from-emerald-50 to-teal-50 border border-emerald-100 p-5 rounded-2xl hover:shadow-md transition-shadow">
                  <div className="text-sm font-medium text-emerald-600 mb-1">Final Candidates</div>
                  <div className="font-black text-3xl text-emerald-600">
                    {pipelineResult.candidate_count}
                  </div>
                </div>
              </div>

              {/* Timing */}
              <div className="mt-8 pt-6 border-t border-slate-100">
                <h3 className="font-semibold text-slate-700 mb-4 text-sm uppercase tracking-wider">Execution Metrics</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                  {Object.entries(pipelineResult.pipeline_timing).map(([key, value]) => (
                    <div key={key} className="flex flex-col bg-slate-50/50 border border-slate-100 p-3 rounded-xl">
                      <span className="text-slate-400 text-xs font-medium mb-1 truncate">{key}</span>
                      <span className="font-mono font-bold text-slate-700">
                        {typeof value === 'number' ? `${value.toFixed(2)}ms` : '-'}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Filter Funnel */}
            <div className="bg-white rounded-2xl shadow-glass border border-slate-200/60 p-6 md:p-8">
              <h2 className="text-xl font-bold text-slate-800 mb-6 flex items-center gap-2">
                <span className="w-2 h-6 bg-blue-500 rounded-full inline-block"></span>
                Filter Funnel
              </h2>
              <FilterFunnel funnel={pipelineResult.funnel} />
            </div>

            {/* Candidate Set Table */}
            <div className="bg-white rounded-2xl shadow-glass border border-slate-200/60 p-6 md:p-8">
              <h2 className="text-xl font-bold text-slate-800 mb-6 flex items-center gap-2">
                <span className="w-2 h-6 bg-teal-500 rounded-full inline-block"></span>
                Candidate Set
              </h2>
              <CandidateTable candidates={pipelineResult.candidate_set} />
            </div>
          </div>
        )}

        {/* Info Panel */}
        {!pipelineResult && (
          <div className="bg-transparent border-2 border-dashed border-slate-300 rounded-3xl p-12 text-center flex flex-col items-center justify-center">
            <div className="w-16 h-16 bg-blue-50 rounded-2xl flex items-center justify-center mb-4">
              <svg className="w-8 h-8 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
              </svg>
            </div>
            <h3 className="text-xl font-bold text-slate-800 mb-2">Awaiting Instructions</h3>
            <p className="text-slate-500 max-w-sm mx-auto">
              Select a user profile above and run the pipeline to visualize the zero-LLM deterministic knowledge filtering.
            </p>
          </div>
        )}
      </main>
    </div>
  );
}
