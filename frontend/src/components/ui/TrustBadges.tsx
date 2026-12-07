import { Sparkles, Tag, TestTube2, Clock } from 'lucide-react';
import { Badge } from './Badge';

export function TestDataBadge() {
  return (
    <Badge variant="ocre">
      <TestTube2 className="h-3 w-3" aria-hidden="true" />
      Dato de prueba
    </Badge>
  );
}

export function ReferentialPriceBadge() {
  return (
    <Badge variant="ampay">
      <Tag className="h-3 w-3" aria-hidden="true" />
      Precio referencial
    </Badge>
  );
}

export function GeneratedByAIBadge() {
  return (
    <Badge variant="ai">
      <Sparkles className="h-3 w-3" aria-hidden="true" />
      Generado por IA
    </Badge>
  );
}

export function EstimateBadge() {
  return (
    <Badge variant="terracota">
      <Clock className="h-3 w-3" aria-hidden="true" />
      Estimación
    </Badge>
  );
}
