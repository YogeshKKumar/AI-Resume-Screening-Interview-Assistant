import { useMutation, useQuery } from "@tanstack/react-query";
import { Bot, Send, Sparkles } from "lucide-react";
import { useState } from "react";
import { Badge, Button, Card, Input } from "../components/ui";
import { api } from "../services/api";
import type { Candidate, Job, Page } from "../types";

export function AIMatch() {
  const [candidateId, setCandidateId] = useState("");
  const [jobId, setJobId] = useState("");
  const [message, setMessage] = useState("Find Python developers with FastAPI and Docker");
  const candidates = useQuery({ queryKey: ["candidates"], queryFn: async () => (await api.get<Page<Candidate>>("/candidates")).data });
  const jobs = useQuery({ queryKey: ["jobs"], queryFn: async () => (await api.get<Page<Job>>("/jobs")).data });
  const match = useMutation({ mutationFn: async () => (await api.post("/ai/match", { candidate_id: candidateId, job_id: jobId })).data });
  const questions = useMutation({ mutationFn: async () => (await api.post("/ai/interview-questions", { candidate_id: candidateId, job_id: jobId, difficulty: "medium" })).data });
  const chat = useMutation({ mutationFn: async () => (await api.post("/ai/chat", { message, context: { candidateId, jobId } })).data });
  return <div className="space-y-5"><div><h1 className="text-2xl font-semibold">AI Match</h1><p className="text-sm text-slate-500">Rank candidates, explain scores, generate interview loops, and chat with recruiting context.</p></div>
    <div className="grid gap-4 lg:grid-cols-3"><Card><h2 className="mb-3 font-semibold">Candidate</h2><select className="h-10 w-full rounded-md border bg-white px-3 dark:bg-slate-900" onChange={(e) => setCandidateId(e.target.value)}><option>Select candidate</option>{candidates.data?.items.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select></Card><Card><h2 className="mb-3 font-semibold">Job</h2><select className="h-10 w-full rounded-md border bg-white px-3 dark:bg-slate-900" onChange={(e) => setJobId(e.target.value)}><option>Select job</option>{jobs.data?.items.map((j) => <option key={j.id} value={j.id}>{j.title}</option>)}</select></Card><Card><h2 className="mb-3 font-semibold">Actions</h2><div className="flex flex-wrap gap-2"><Button onClick={() => match.mutate()}><Sparkles size={16} />Match</Button><Button onClick={() => questions.mutate()}><Bot size={16} />Questions</Button></div></Card></div>
    {match.data && <Card><div className="flex items-center gap-3"><div className="text-4xl font-semibold">{match.data.score}%</div><Badge>{match.data.recommendation}</Badge></div><p className="mt-3 text-sm text-slate-600 dark:text-slate-300">{match.data.explanation}</p><div className="mt-3 flex gap-2">{match.data.missing_skills.map((s: string) => <Badge key={s}>{s}</Badge>)}</div></Card>}
    {questions.data && <Card><h2 className="mb-3 font-semibold">Interview questions</h2><div className="grid gap-3 md:grid-cols-2">{Object.entries(questions.data.questions).map(([section, items]) => <div key={section}><h3 className="capitalize text-sm font-semibold">{section}</h3><ul className="mt-2 list-disc pl-5 text-sm text-slate-600 dark:text-slate-300">{(items as string[]).map((q) => <li key={q}>{q}</li>)}</ul></div>)}</div></Card>}
    <Card><h2 className="mb-3 font-semibold">AI chat assistant</h2><div className="flex gap-2"><Input value={message} onChange={(e) => setMessage(e.target.value)} /><Button onClick={() => chat.mutate()}><Send size={16} /></Button></div>{chat.data && <p className="mt-4 rounded-md bg-slate-100 p-4 text-sm dark:bg-slate-900">{chat.data.answer}</p>}</Card>
  </div>;
}
