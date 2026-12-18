import { Button } from "@/components/ui/button";
import { ANSWER_OPTIONS, type Answer } from "@/lib/rhythm";

export function AnswerButtons({ value, onChange, disabled }: { value: Answer | null; onChange: (a: Answer) => void; disabled?: boolean }) {
  return (
    <div className="flex flex-wrap gap-2">
      {ANSWER_OPTIONS.map((o) => (
        <Button
          key={o.value}
          type="button"
          variant={value === o.value ? "default" : "outline"}
          disabled={disabled}
          onClick={() => onChange(o.value)}
          aria-pressed={value === o.value}
        >
          {o.label}
        </Button>
      ))}
    </div>
  );
}
