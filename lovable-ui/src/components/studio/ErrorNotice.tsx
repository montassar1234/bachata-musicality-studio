import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { WifiOff } from "lucide-react";

export function ErrorNotice({ error }: { error: unknown }) {
  if (!error) return null;
  return (
    <Alert variant="destructive">
      <WifiOff className="size-4" />
      <AlertTitle>Connexion au backend impossible</AlertTitle>
      <AlertDescription>{error instanceof Error ? error.message : "Erreur inconnue."}</AlertDescription>
    </Alert>
  );
}
