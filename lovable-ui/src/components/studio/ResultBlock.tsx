import { Alert, AlertDescription } from "@/components/ui/alert";
import type { CompareAnswerResponse } from "@/lib/api";
import { VerdictCard } from "./VerdictCard";

export function ResultBlock({ result }: { result: CompareAnswerResponse }) {
  if (result.reference_available && result.verdict) {
    return <VerdictCard verdict={result.verdict} detail={result.expected_sequence ? `Séquence de référence : ${result.expected_sequence}.` : "Comparé à l'annotation de référence."} />;
  }
  return (
    <Alert>
      <AlertDescription>
        <strong>Résultat indicatif, sans vérité de référence.</strong> {result.uncertainty_note ?? "Aucune annotation n'existe pour cet extrait : aucune réponse définitive n'est donnée."}
      </AlertDescription>
    </Alert>
  );
}
