import { useMutation } from "@tanstack/react-query";
import { FileUp, UploadCloud } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button, Card } from "../components/ui";
import { api } from "../services/api";
import type { Candidate } from "../types";

export function Upload() {
  const [progress, setProgress] = useState(0);
  const navigate = useNavigate();
  const upload = useMutation({
    mutationFn: async (files: FileList) => {
      const form = new FormData();
      form.append("file", files[0]);
      const { data } = await api.post<Candidate>("/candidates/upload", form, { onUploadProgress: (e) => setProgress(Math.round((e.loaded / (e.total || e.loaded)) * 100)) });
      return data;
    },
    onSuccess: (candidate) => navigate(`/candidates/${candidate.id}`)
  });
  return (
    <div className="space-y-5"><div><h1 className="text-2xl font-semibold">Upload Resume</h1><p className="text-sm text-slate-500">PDF and DOCX parsing with AI summary, skill extraction, and profile creation.</p></div>
      <Card><label className="flex min-h-80 cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed border-slate-300 text-center dark:border-slate-700"><UploadCloud size={44} className="mb-4 text-brand" /><span className="font-medium">Drop resumes here or browse</span><span className="mt-1 text-sm text-slate-500">Bulk flow supports selecting multiple files; this demo uploads the first selected file.</span><input className="hidden" type="file" accept=".pdf,.docx,.txt" onChange={(e) => e.target.files && upload.mutate(e.target.files)} /></label>{progress > 0 && <div className="mt-4 h-2 rounded-full bg-slate-200"><div className="h-2 rounded-full bg-brand transition-all" style={{ width: `${progress}%` }} /></div>}<Button className="mt-4"><FileUp size={16} />Upload selected resume</Button></Card>
    </div>
  );
}
