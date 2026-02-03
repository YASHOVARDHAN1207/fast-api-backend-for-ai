import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ArrowUp, ArrowDown } from 'lucide-react';

interface CallMetricsProps {
  title: string;
  value: string;
  trend?: number;
}

export default function CallMetrics({ title, value, trend }: CallMetricsProps) {
  const isPositive = trend && trend > 0;

  return (
    <Card className="bg-card border-border hover:border-accent/50 transition-colors">
      <CardHeader className="pb-3">
        <CardTitle className="text-sm font-medium text-muted-foreground">{title}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex items-end justify-between">
          <div className="text-2xl font-bold text-foreground">{value}</div>
          {trend !== undefined && (
            <div className={`flex items-center text-xs font-semibold ${
              isPositive ? 'text-green-500' : 'text-red-500'
            }`}>
              {isPositive ? <ArrowUp className="w-3 h-3" /> : <ArrowDown className="w-3 h-3" />}
              <span className="ml-1">{Math.abs(trend)}%</span>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
