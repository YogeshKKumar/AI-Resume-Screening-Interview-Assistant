import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowRight, BrainCircuit, CheckCircle2, LockKeyhole, Sparkles } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Navigate, useNavigate } from "react-router-dom";
import { z } from "zod";
import { Button, Card, Input } from "../components/ui";
import { useAuth } from "../store/auth";

const schema = z.object({ full_name: z.string().optional(), email: z.string().email(), password: z.string().min(8) });
type FormData = z.infer<typeof schema>;

export function Auth({ mode }: { mode: "login" | "register" | "forgot" }) {
  const { user, login, register } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const { register: field, handleSubmit, formState: { isSubmitting } } = useForm<FormData>({ resolver: zodResolver(schema) });
  if (user) return <Navigate to="/" replace />;

  return (
    <div className="relative grid min-h-screen overflow-hidden bg-slate-950 text-white lg:grid-cols-[1.1fr_.9fr]">
      <section className="aurora-panel hidden min-h-screen flex-col justify-between p-10 lg:flex">
        <div className="relative z-10 flex items-center gap-3">
          <div className="grid size-12 place-items-center rounded-lg bg-gradient-to-br from-cyan-300 via-blue-500 to-orange-400 shadow-xl shadow-cyan-500/20"><Sparkles size={23} /></div>
          <div><div className="text-lg font-semibold">HireMind AI</div><div className="text-sm text-cyan-100/70">Enterprise resume screening</div></div>
        </div>
        <div className="relative z-10 max-w-2xl">
          <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-cyan-300/25 bg-cyan-300/10 px-3 py-1 text-sm text-cyan-100"><BrainCircuit size={16} /> AI-ranked recruiting workspace</div>
          <h1 className="text-5xl font-semibold leading-tight text-white xl:text-6xl">Screen resumes, explain matches, and build interview loops in minutes.</h1>
          <p className="mt-5 max-w-xl text-base leading-7 text-slate-300">A premium hiring cockpit for HR teams with parsing, ranking, semantic search, analytics, and interview intelligence in one operational dashboard.</p>
          <div className="mt-8 grid max-w-xl gap-3 sm:grid-cols-3">
            {["Semantic search", "AI match scores", "Interview kits"].map((item) => <div key={item} className="rounded-lg border border-white/12 bg-white/8 p-3 text-sm text-slate-200"><CheckCircle2 className="mb-2 text-cyan-200" size={18} />{item}</div>)}
          </div>
        </div>
        <div className="relative z-10 text-sm text-slate-400">Trusted workflow style inspired by Linear, Vercel, GitHub, and modern AI tools.</div>
      </section>

      <section className="grid min-h-screen place-items-center p-4 sm:p-8">
        <Card className="w-full max-w-md border-white/15 bg-white/10 p-7 text-white shadow-2xl shadow-black/30">
          <div className="mb-7 flex items-center gap-3 lg:hidden"><div className="grid size-10 place-items-center rounded-lg bg-gradient-to-br from-cyan-300 to-blue-500"><Sparkles size={20} /></div><div><h1 className="text-xl font-semibold">HireMind AI</h1><p className="text-sm text-slate-300">Resume intelligence workspace</p></div></div>
          <div className="mb-6">
            <div className="mb-2 flex items-center gap-2 text-sm text-cyan-100"><LockKeyhole size={16} /> Secure workspace access</div>
            <h2 className="text-2xl font-semibold">{mode === "register" ? "Create your hiring command center" : mode === "forgot" ? "Recover access" : "Welcome back"}</h2>
            <p className="mt-2 text-sm text-slate-300">Use admin@example.com and Password123! after registering.</p>
          </div>
          <form onSubmit={handleSubmit(async (values) => { setError(""); try { mode === "register" ? await register(values.full_name || "Admin User", values.email, values.password) : await login(values.email, values.password); navigate("/"); } catch (err) { setError("Could not authenticate with those credentials."); } })} className="space-y-4">
            {mode === "register" && <Input placeholder="Full name" className="border-white/15 bg-white/10 text-white placeholder:text-slate-400" {...field("full_name")} />}
            <Input placeholder="Email" type="email" className="border-white/15 bg-white/10 text-white placeholder:text-slate-400" {...field("email")} />
            {mode !== "forgot" && <Input placeholder="Password" type="password" className="border-white/15 bg-white/10 text-white placeholder:text-slate-400" {...field("password")} />}
            {error && <p className="rounded-md border border-red-400/30 bg-red-500/10 p-3 text-sm text-red-100">{error}</p>}
            <Button disabled={isSubmitting} className="w-full bg-gradient-to-r from-cyan-300 via-blue-500 to-orange-400 text-slate-950 shadow-lg shadow-cyan-500/20 hover:opacity-95">
              {mode === "register" ? "Create account" : mode === "forgot" ? "Send reset link" : "Sign in"}<ArrowRight size={16} />
            </Button>
          </form>
          <div className="mt-5 flex justify-between text-sm text-slate-300">
            <a href="/forgot-password" className="hover:text-white">Forgot password</a><a href={mode === "register" ? "/login" : "/register"} className="hover:text-white">{mode === "register" ? "Sign in" : "Create account"}</a>
          </div>
        </Card>
      </section>
    </div>
  );
}
