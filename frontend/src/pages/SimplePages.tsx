import { useQuery } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { Card, Badge, Button, Input } from "../components/ui";
import { api } from "../services/api";
import type { User } from "../types";

export function History() {
  const { data } = useQuery({ queryKey: ["history"], queryFn: async () => (await api.get("/history")).data, retry: false });
  return <Shell title="History" subtitle="Resume analysis, match history, summaries, audit versions, and generated reports.">{(data ?? []).length ? JSON.stringify(data, null, 2) : "No AI history yet."}</Shell>;
}

export function Users() {
  const { data } = useQuery({ queryKey: ["users"], queryFn: async () => (await api.get<User[]>("/users")).data, retry: false });
  return <div className="space-y-5"><div><h1 className="text-2xl font-semibold">Users & Roles</h1><p className="text-sm text-slate-500">Admin, HR, recruiter access and permissions.</p></div><div className="grid gap-4 md:grid-cols-2">{data?.map((u) => <Card key={u.id}><div className="flex items-center justify-between"><div><div className="font-semibold">{u.full_name}</div><div className="text-sm text-slate-500">{u.email}</div></div><Badge>{u.role}</Badge></div></Card>)}</div></div>;
}

export function Settings() {
  return <div className="space-y-5"><div><h1 className="text-2xl font-semibold">Settings</h1><p className="text-sm text-slate-500">Workspace preferences, AI providers, email, storage, and security.</p></div><Card className="grid gap-4 md:grid-cols-2"><Input defaultValue="mock" /><Input defaultValue="Local storage" /><Input defaultValue="SMTP localhost" /><Input defaultValue="Rate limit 200/minute" /><Button>Save settings</Button></Card></div>;
}

export function Profile() {
  return <Shell title="Profile" subtitle="Personal account, notifications, shortcuts, and API preferences.">Profile preferences are synchronized with the authenticated account.</Shell>;
}

export function NotFound() {
  return <Shell title="Page not found" subtitle="The requested workspace view does not exist.">Use the sidebar to return to the hiring workspace.</Shell>;
}

function Shell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return <div className="space-y-5"><div><h1 className="text-2xl font-semibold">{title}</h1><p className="text-sm text-slate-500">{subtitle}</p></div><Card><pre className="whitespace-pre-wrap text-sm">{children}</pre></Card></div>;
}
