import { useQuery } from "@tanstack/react-query";
import type { ReactElement } from "react";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Card } from "../components/ui";
import { api } from "../services/api";
import type { Dashboard } from "../types";

export function Analytics() {
  const { data } = useQuery({ queryKey: ["analytics"], queryFn: async () => (await api.get<Dashboard>("/analytics/dashboard")).data });
  return <div className="space-y-5"><div><h1 className="text-2xl font-semibold">Analytics</h1><p className="text-sm text-slate-500">Skill distribution, experience bands, recruiter activity, trends, and matching signals.</p></div><div className="grid gap-4 lg:grid-cols-2"><Chart title="Skill distribution"><PieChart><Pie data={data?.top_skills ?? []} dataKey="value" nameKey="name" outerRadius={100} fill="#2563eb" label /></PieChart></Chart><Chart title="Experience distribution"><BarChart data={data?.experience_distribution ?? []}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="years" /><YAxis /><Tooltip /><Bar dataKey="value" fill="#f97316" radius={4} /></BarChart></Chart><Chart title="Hiring line"><LineChart data={data?.hiring_trends ?? []}><XAxis dataKey="date" /><YAxis /><Tooltip /><Line dataKey="candidates" stroke="#10b981" strokeWidth={2} /></LineChart></Chart><Chart title="Activity heat map"><AreaChart data={data?.active_recruiters ?? []}><XAxis dataKey="name" /><YAxis /><Tooltip /><Area dataKey="value" fill="#2563eb" stroke="#2563eb" /></AreaChart></Chart></div></div>;
}

function Chart({ title, children }: { title: string; children: ReactElement }) {
  return <Card><h2 className="mb-4 font-semibold">{title}</h2><div className="h-80"><ResponsiveContainer>{children}</ResponsiveContainer></div></Card>;
}
