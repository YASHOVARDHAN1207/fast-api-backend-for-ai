import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';

interface StatusDistribution {
  status: string;
  count: number;
  color: string;
}

interface RealTimeStatusProps {
  statusDistribution: StatusDistribution[];
}

export default function RealTimeStatus({ statusDistribution }: RealTimeStatusProps) {
  const total = statusDistribution.reduce((sum, s) => sum + s.count, 0);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'COMPLETED':
        return 'bg-green-500/10 text-green-500 border-green-500/30';
      case 'PROCESSING_AI':
        return 'bg-blue-500/10 text-blue-500 border-blue-500/30';
      case 'IN_PROGRESS':
        return 'bg-yellow-500/10 text-yellow-500 border-yellow-500/30';
      case 'FAILED':
        return 'bg-red-500/10 text-red-500 border-red-500/30';
      case 'ARCHIVED':
        return 'bg-gray-500/10 text-gray-500 border-gray-500/30';
      default:
        return 'bg-gray-500/10 text-gray-500 border-gray-500/30';
    }
  };

  return (
    <Card className="bg-card border-border">
      <CardHeader>
        <CardTitle className="text-lg">Call Status Distribution</CardTitle>
        <CardDescription>Real-time call state machine status</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          {statusDistribution.map((status) => {
            const percentage = ((status.count / total) * 100).toFixed(1);
            return (
              <div key={status.status} className="flex flex-col items-center space-y-3">
                <div className="text-center">
                  <div className="text-2xl font-bold text-foreground">{status.count}</div>
                  <div className="text-xs text-muted-foreground mt-1">{percentage}%</div>
                </div>
                <Badge variant="outline" className={`text-xs ${getStatusColor(status.status)}`}>
                  {status.status.replace(/_/g, ' ')}
                </Badge>
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
