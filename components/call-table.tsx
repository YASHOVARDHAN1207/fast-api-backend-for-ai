'use client';

import { useState } from 'react';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';

interface Call {
  id: string;
  status: string;
  duration: number;
  sentiment: string;
  transcription: string;
  retries: number;
  timestamp: string;
}

export default function CallTable() {
  const [page, setPage] = useState(1);
  const pageSize = 10;

  // Sample data - will be replaced with real API data
  const sampleCalls: Call[] = [
    {
      id: 'CALL-20250202-001',
      status: 'COMPLETED',
      duration: 2.3,
      sentiment: 'Positive',
      transcription: 'Agent handled request efficiently',
      retries: 0,
      timestamp: '2025-02-02 14:32:10',
    },
    {
      id: 'CALL-20250202-002',
      status: 'COMPLETED',
      duration: 3.1,
      sentiment: 'Neutral',
      transcription: 'Standard inquiry processed',
      retries: 1,
      timestamp: '2025-02-02 14:31:45',
    },
    {
      id: 'CALL-20250202-003',
      status: 'PROCESSING_AI',
      duration: 1.8,
      sentiment: 'Pending',
      transcription: 'Call in processing',
      retries: 0,
      timestamp: '2025-02-02 14:31:20',
    },
    {
      id: 'CALL-20250202-004',
      status: 'COMPLETED',
      duration: 2.9,
      sentiment: 'Negative',
      transcription: 'Customer expressed dissatisfaction',
      retries: 2,
      timestamp: '2025-02-02 14:30:55',
    },
    {
      id: 'CALL-20250202-005',
      status: 'FAILED',
      duration: 0.0,
      sentiment: 'N/A',
      transcription: 'Processing failed after retries',
      retries: 3,
      timestamp: '2025-02-02 14:30:30',
    },
    {
      id: 'CALL-20250202-006',
      status: 'COMPLETED',
      duration: 2.5,
      sentiment: 'Positive',
      transcription: 'Successful interaction',
      retries: 0,
      timestamp: '2025-02-02 14:29:10',
    },
    {
      id: 'CALL-20250202-007',
      status: 'IN_PROGRESS',
      duration: 1.2,
      sentiment: 'Pending',
      transcription: 'Call ongoing',
      retries: 0,
      timestamp: '2025-02-02 14:28:50',
    },
    {
      id: 'CALL-20250202-008',
      status: 'COMPLETED',
      duration: 2.7,
      sentiment: 'Neutral',
      transcription: 'Routine call handled',
      retries: 1,
      timestamp: '2025-02-02 14:28:20',
    },
  ];

  const getStatusBadgeClass = (status: string) => {
    switch (status) {
      case 'COMPLETED':
        return 'bg-green-500/10 text-green-500 border-green-500/30';
      case 'PROCESSING_AI':
        return 'bg-blue-500/10 text-blue-500 border-blue-500/30';
      case 'IN_PROGRESS':
        return 'bg-yellow-500/10 text-yellow-500 border-yellow-500/30';
      case 'FAILED':
        return 'bg-red-500/10 text-red-500 border-red-500/30';
      default:
        return 'bg-gray-500/10 text-gray-500 border-gray-500/30';
    }
  };

  const getSentimentBadgeClass = (sentiment: string) => {
    switch (sentiment) {
      case 'Positive':
        return 'bg-green-500/10 text-green-500';
      case 'Neutral':
        return 'bg-gray-500/10 text-gray-400';
      case 'Negative':
        return 'bg-red-500/10 text-red-500';
      default:
        return 'bg-gray-500/10 text-gray-400';
    }
  };

  const startIdx = (page - 1) * pageSize;
  const endIdx = startIdx + pageSize;
  const paginatedCalls = sampleCalls.slice(startIdx, endIdx);
  const totalPages = Math.ceil(sampleCalls.length / pageSize);

  return (
    <Card className="bg-card border-border">
      <CardHeader>
        <CardTitle className="text-lg">Recent Calls</CardTitle>
        <CardDescription>Latest call processing records</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="rounded-lg border border-border overflow-hidden">
          <Table>
            <TableHeader className="bg-muted/50">
              <TableRow className="border-border">
                <TableHead className="text-foreground">Call ID</TableHead>
                <TableHead className="text-foreground">Status</TableHead>
                <TableHead className="text-foreground">Sentiment</TableHead>
                <TableHead className="text-foreground">Duration (s)</TableHead>
                <TableHead className="text-foreground">Retries</TableHead>
                <TableHead className="text-foreground">Timestamp</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {paginatedCalls.map((call) => (
                <TableRow key={call.id} className="border-border hover:bg-muted/30">
                  <TableCell className="font-mono text-sm text-accent">{call.id}</TableCell>
                  <TableCell>
                    <Badge variant="outline" className={`text-xs ${getStatusBadgeClass(call.status)}`}>
                      {call.status}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <Badge variant="outline" className={`text-xs ${getSentimentBadgeClass(call.sentiment)}`}>
                      {call.sentiment}
                    </Badge>
                  </TableCell>
                  <TableCell className="text-sm">{call.duration.toFixed(2)}</TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      {call.retries > 0 && (
                        <Badge variant="secondary" className="text-xs bg-yellow-500/20 text-yellow-500">
                          {call.retries}
                        </Badge>
                      )}
                      {call.retries === 0 && <span className="text-xs text-muted-foreground">-</span>}
                    </div>
                  </TableCell>
                  <TableCell className="text-xs text-muted-foreground">{call.timestamp}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>

        {/* Pagination */}
        <div className="flex items-center justify-between mt-6">
          <div className="text-sm text-muted-foreground">
            Showing {startIdx + 1} to {Math.min(endIdx, sampleCalls.length)} of {sampleCalls.length} calls
          </div>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setPage(Math.max(1, page - 1))}
              disabled={page === 1}
              className="text-xs"
            >
              Previous
            </Button>
            <div className="flex items-center gap-2">
              {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => (
                <Button
                  key={p}
                  variant={page === p ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setPage(p)}
                  className="text-xs w-8 h-8 p-0"
                >
                  {p}
                </Button>
              ))}
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setPage(Math.min(totalPages, page + 1))}
              disabled={page === totalPages}
              className="text-xs"
            >
              Next
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
