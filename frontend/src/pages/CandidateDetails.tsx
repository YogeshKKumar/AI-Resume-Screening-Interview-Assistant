import { useMutation, useQuery } from "@tanstack/react-query";
import { Download, MessageSquare, Sparkles } from "lucide-react";
import { useParams } from "react-router-dom";
import { Badge, Button, Card, Textarea } from "../components/ui";
import { api } from "../services/api";
import type { Candidate } from "../types";

export function CandidateDetails() {
  const { id } = useParams();
  const { data } = useQuery({ queryKey: ["candidate", id], queryFn: async () => (await api.get<Candidate>(`/candidates/${id}`)).data });
  const note = useMutation({ mutationFn: (body: string) => api.post(`/candidates/${id}/notes`, { body }) });
  return (
    <div className="space-y-5">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center"><div><h1 className="text-2xl font-semibold">{data?.name ?? "Candidate"}</h1><p className="text-sm text-slate-500">{data?.email} · {data?.phone}</p></div><div className="flex gap-2"><Button><Download size={16} />Export PDF</Button><Button><Sparkles size={16} />Generate report</Button></div></div>
      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2"><h2 className="font-semibold">Profile</h2><div className="mt-4 flex flex-wrap gap-2">{data?.skills.map((s) => <Badge key={s.id}>{s.name}</Badge>)}</div><div className="mt-6 grid gap-3 sm:grid-cols-3"><Stat label="Experience" value={`${data?.total_experience ?? 0} yrs`} /><Stat label="Status" value={data?.status ?? "new"} /><Stat label="Company" value={data?.current_company ?? "N/A"} /></div></Card>
        <Card><h2 className="mb-3 font-semibold">Timeline</h2>{["Uploaded resume", "AI summary generated", "Ready for matching"].map((x) => <div key={x} className="border-l border-slate-200 pb-4 pl-4 text-sm dark:border-slate-700"><div className="font-medium">{x}</div><div className="text-xs text-slate-500">Recent activity</div></div>)}</Card>
      </div>
      <Card><h2 className="mb-3 flex items-center gap-2 font-semibold"><MessageSquare size={18} />Notes and comments</h2><Textarea id="note" placeholder="Add recruiter note" /><Button className="mt-3" onClick={() => note.mutate((document.getElementById("note") as HTMLTextAreaElement).value)}>Add note</Button></Card>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return <div className="rounded-md border border-slate-200 p-4 dark:border-slate-700"><div className="text-xs text-slate-500">{label}</div><div className="mt-1 font-semibold">{value}</div></div>;
}
