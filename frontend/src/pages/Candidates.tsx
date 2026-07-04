import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Eye, Pin, Search, Trash2 } from "lucide-react";
import { Link } from "react-router-dom";
import { Badge, Card, GhostButton, Input, Skeleton } from "../components/ui";
import { api } from "../services/api";
import type { Candidate, Page } from "../types";

export function Candidates() {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({ queryKey: ["candidates"], queryFn: async () => (await api.get<Page<Candidate>>("/candidates")).data });
  const remove = useMutation({ mutationFn: (id: string) => api.delete(`/candidates/${id}`), onSuccess: () => qc.invalidateQueries({ queryKey: ["candidates"] }) });
  return (
    <div className="space-y-5">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center"><div><h1 className="text-2xl font-semibold">Candidates</h1><p className="text-sm text-slate-500">Search, filter, rank, pin, and manage candidate profiles.</p></div><Link className="rounded-md bg-ink px-4 py-2 text-sm font-medium text-white dark:bg-white dark:text-ink" to="/upload">Upload resume</Link></div>
      <Card className="p-3"><div className="flex items-center gap-2"><Search size={18} className="text-slate-400" /><Input placeholder="Search by name, email, company, skills" className="border-0 bg-transparent focus:ring-0" /></div></Card>
      <Card className="overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500 dark:bg-slate-900"><tr><th className="p-4">Candidate</th><th>Skills</th><th>Experience</th><th>Status</th><th>Actions</th></tr></thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {isLoading && Array.from({ length: 5 }).map((_, i) => <tr key={i}><td className="p-4" colSpan={5}><Skeleton className="h-10" /></td></tr>)}
              {data?.items.map((c) => <tr key={c.id} className="hover:bg-slate-50/70 dark:hover:bg-white/5"><td className="p-4"><div className="flex items-center gap-3"><div className="grid size-10 place-items-center rounded-md bg-blue-100 font-semibold text-brand">{c.name.slice(0, 1)}</div><div><div className="font-medium">{c.name}</div><div className="text-xs text-slate-500">{c.email ?? "No email"} · {c.current_company ?? "Independent"}</div></div>{c.is_pinned && <Pin size={14} className="text-coral" />}</div></td><td className="space-x-1">{c.skills.slice(0, 4).map((s) => <Badge key={s.id}>{s.name}</Badge>)}</td><td>{c.total_experience} yrs</td><td><Badge>{c.status}</Badge></td><td><div className="flex gap-1"><Link to={`/candidates/${c.id}`}><GhostButton aria-label="View"><Eye size={16} /></GhostButton></Link><GhostButton aria-label="Delete" onClick={() => remove.mutate(c.id)}><Trash2 size={16} /></GhostButton></div></td></tr>)}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
