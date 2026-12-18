import { useState } from "react";
import { createFileRoute } from "@tanstack/react-router";
import { z } from "zod";
import { AudioWaveform } from "lucide-react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { BeginnerExercise } from "@/components/studio/BeginnerExercise";
import { RealMusicLab } from "@/components/studio/RealMusicLab";
import { MultiLlmPanel } from "@/components/studio/MultiLlmPanel";
import { Badge } from "@/components/ui/badge";
import { api, API_BASE_URL } from "@/lib/api";
import type { AnalysisEntry } from "@/components/studio/shared";

const search = z.object({ mode: z.string().optional() });

export const Route = createFileRoute("/")({
  validateSearch: search,
  head: () => ({
    meta: [
      { title: "Bachata Musicality Studio" },
      { name: "description", content: "Entraînez votre oreille : Derecho, Majao, Mambo, sur rythme généré ou musique réelle." },
      { property: "og:title", content: "Bachata Musicality Studio" },
      { property: "og:description", content: "Entraînez votre oreille : Derecho, Majao, Mambo, sur rythme généré ou musique réelle." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Index,
});

const MODES = ["exercice", "labo", "analyse"];

function Index() {
  const { mode } = Route.useSearch();
  const navigate = Route.useNavigate();
  const tab = mode && MODES.includes(mode) ? mode : "exercice";
  const [comparison, setComparison] = useState(false);
  const [entry, setEntry] = useState<AnalysisEntry | null>(null);
  const demo = api.mode === "demo";

  return (
    <main className="mx-auto max-w-5xl px-4 py-8 sm:py-12">
      <header className="mb-6 flex items-center gap-3">
        <div className="grid size-11 shrink-0 place-items-center rounded-xl bg-primary text-primary-foreground shadow-(--glow)">
          <AudioWaveform className="size-6" />
        </div>
        <div className="min-w-0">
          <h1 className="truncate text-2xl font-bold tracking-tight sm:text-3xl">Bachata Musicality Studio</h1>
          <p className="text-sm text-muted-foreground">Derecho, Majao, Mambo : entraînez votre oreille.</p>
        </div>
      </header>
      <div className="mb-6 flex flex-wrap items-center gap-2 text-sm">
        {demo ? (
          <Badge className="bg-warning text-primary-foreground">Mode démo</Badge>
        ) : (
          <Badge variant="outline">Backend</Badge>
        )}
        <span className="text-muted-foreground">
          {demo
            ? "Données simulées dans le navigateur, aucun modèle de langage connecté."
            : API_BASE_URL ?? "Aucune adresse de backend configurée"}
        </span>
      </div>
      <Tabs value={tab} onValueChange={(v) => void navigate({ to: ".", search: { mode: v } })}>
        <TabsList className="mb-6 grid h-auto w-full grid-cols-3">
          <TabsTrigger value="exercice" className="py-2">Exercice</TabsTrigger>
          <TabsTrigger value="labo" className="py-2">Musique réelle</TabsTrigger>
          <TabsTrigger value="analyse" className="py-2">Multi-modèles</TabsTrigger>
        </TabsList>
        <TabsContent value="exercice" forceMount className="data-[state=inactive]:hidden">
          <BeginnerExercise comparison={comparison} onResult={setEntry} />
        </TabsContent>
        <TabsContent value="labo" forceMount className="data-[state=inactive]:hidden">
          <RealMusicLab comparison={comparison} onResult={setEntry} />
        </TabsContent>
        <TabsContent value="analyse" forceMount className="data-[state=inactive]:hidden">
          <MultiLlmPanel comparison={comparison} onComparison={setComparison} entry={entry} demo={demo} />
        </TabsContent>
      </Tabs>
    </main>
  );
}
