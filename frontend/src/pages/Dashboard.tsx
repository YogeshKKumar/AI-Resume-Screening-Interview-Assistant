import { useQuery } from "@tanstack/react-query";
import { Activity, ArrowUpRight, BriefcaseBusiness, Gauge, Sparkles, Users, Wand2 } from "lucide-react";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Badge, Button, Card, Skeleton } from "../components/ui";
import { api } from "../services/api";
import type { Dashboard as DashboardType } from "../types";

const icons = [Users, BriefcaseBusiness, Gauge, Activity];

export function Dashboard() {
  const { data, isLoading } = useQuery({ queryKey: ["analytics"], queryFn: async () => (await api.get<DashboardType>("/analytics/dashboard")).data, retry: false });
  return (
    <div className="space-y-6 text-slate-100">
      <section className="aurora-panel rounded-lg p-6 sm:p-8">
        <div className="relative z-10 grid gap-6 lg:grid-cols-[1.2fr_.8fr] lg:items-center">
          <div>
            <Badge className="border-cyan-300/25 bg-cyan-300/10 text-cyan-100"><Sparkles size={14} className="mr-1" /> AI screening suite</Badge>
            <h1 className="mt-4 max-w-3xl text-3xl font-semibold leading-tight text-white sm:text-5xl">Recruiting intelligence that feels fast, focused, and executive-ready.</h1>
            <p className="mt-4 max-w-2xl text-sm leading-6 text-slate-300 sm:text-base">Track candidates, parse resumes, rank job matches, generate interview kits, and watch hiring signals move across the pipeline.</p>
            <div className="mt-6 flex flex-wrap gap-3"><Button className="bg-white text-slate-950 hover:bg-cyan-50"><Wand2 size={16} />Run AI match</Button><Button className="bg-cyan-300 text-slate-950 hover:bg-cyan-200"><ArrowUpRight size={16} />Upload resume</Button></div>
          </div>
          <div className="grid gap-3 rounded-lg border border-white/12 bg-white/8 p-4">
            {["Resume parsing", "Semantic search", "Hiring analytics", "Interview questions"].map((item, index) => (
              <div key={item} className="flex items-center justify-between rounded-md border border-white/10 bg-slate-950/38 px-4 py-3 text-sm">
                <span>{item}</span><span className="text-cyan-200">{88 - index * 7}%</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {isLoading ? Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-32" />) : data?.cards.map((card, i) => { const Icon = icons[i] ?? Activity; return <Card key={card.label} className="metric-card text-white"><div className="flex items-center justify-between"><div><p className="text-sm text-slate-300">{card.label}</p><p className="mt-2 text-3xl font-semibold">{card.value}</p><p className="mt-2 text-xs text-cyan-100">Live workspace metric</p></div><div className="grid size-11 place-items-center rounded-lg bg-white/10 text-cyan-200"><Icon /></div></div></Card>; })}
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2 text-white"><h2 className="mb-4 font-semibold">Hiring trends</h2><div className="h-72"><ResponsiveContainer><AreaChart data={data?.hiring_trends ?? []}><defs><linearGradient id="trend" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="#22d3ee" stopOpacity=".5" /><stop offset="100%" stopColor="#22d3ee" stopOpacity="0" /></linearGradient></defs><CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,.22)" /><XAxis dataKey="date" stroke="#94a3b8" /><YAxis stroke="#94a3b8" /><Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(255,255,255,.14)", color: "#fff" }} /><Area dataKey="candidates" stroke="#22d3ee" fill="url(#trend)" /></AreaChart></ResponsiveContainer></div></Card>
        <Card className="text-white"><h2 className="mb-4 font-semibold">Top skills</h2><div className="h-72"><ResponsiveContainer><BarChart data={data?.top_skills ?? []} layout="vertical"><XAxis type="number" hide /><YAxis type="category" dataKey="name" width={92} stroke="#94a3b8" /><Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(255,255,255,.14)", color: "#fff" }} /><Bar dataKey="value" fill="#f97316" radius={4} /></BarChart></ResponsiveContainer></div></Card>
      </div>
    </div>
  );
}
