import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Copy, Plus } from "lucide-react";
import { useState } from "react";
import { Badge, Button, Card, Input, Textarea } from "../components/ui";
import { api } from "../services/api";
import type { Job, Page } from "../types";

export function Jobs() {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const { data } = useQuery({ queryKey: ["jobs"], queryFn: async () => (await api.get<Page<Job>>("/jobs")).data });
  const create = useMutation({ mutationFn: () => api.post("/jobs", seedJob()), onSuccess: () => { setOpen(false); qc.invalidateQueries({ queryKey: ["jobs"] }); } });
  return <div className="space-y-5"><div className="flex justify-between"><div><h1 className="text-2xl font-semibold">Jobs</h1><p className="text-sm text-slate-500">Create, clone, archive, and match job descriptions.</p></div><Button onClick={() => setOpen(!open)}><Plus size={16} />New job</Button></div>{open && <Card className="grid gap-3 md:grid-cols-2"><Input placeholder="Title" /><Input placeholder="Department" /><Textarea className="md:col-span-2" placeholder="Description" /><Button onClick={() => create.mutate()}>Create complete sample job</Button></Card>}<div className="grid gap-4 lg:grid-cols-2">{data?.items.map((job) => <Card key={job.id}><div className="flex items-start justify-between gap-3"><div><h2 className="font-semibold">{job.title}</h2><p className="text-sm text-slate-500">{job.department} · {job.location} · {job.employment_type}</p></div><Button onClick={() => api.post(`/jobs/${job.id}/clone`).then(() => qc.invalidateQueries({ queryKey: ["jobs"] }))}><Copy size={16} />Clone</Button></div><p className="mt-4 line-clamp-3 text-sm text-slate-600 dark:text-slate-300">{job.description}</p><div className="mt-4 flex flex-wrap gap-2">{job.required_skills.map((s) => <Badge key={s}>{s}</Badge>)}</div></Card>)}</div></div>;
}

function seedJob() {
  return { title: "Senior Python FastAPI Engineer", department: "Engineering", required_skills: ["python", "fastapi", "postgresql", "docker"], preferred_skills: ["react", "redis", "celery"], minimum_experience: 4, maximum_experience: 9, location: "Remote", employment_type: "Full-time", salary_range: "$120k-$170k", description: "Build enterprise AI workflows, APIs, and data systems for recruiting automation.", responsibilities: ["Design async APIs", "Own integrations", "Improve reliability"], qualifications: ["Production FastAPI experience", "Strong SQLAlchemy knowledge"] };
}
