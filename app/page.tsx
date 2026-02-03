'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import CallTable from '@/components/call-table';
import CallMetrics from '@/components/call-metrics';
import RealTimeStatus from '@/components/real-time-status';

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('overview');
  const [autoRefresh, setAutoRefresh] = useState(true);

  // Sample data - will be replaced with real API data
  const callMetricsData = [
    { time: '00:00', total: 120, completed: 85, processing: 25, failed: 10 },
    { time: '02:00', total: 145, completed: 110, processing: 20, failed: 15 },
    { time: '04:00', total: 98, completed: 72, processing: 18, failed: 8 },
    { time: '06:00', total: 210, completed: 165, processing: 35, failed: 10 },
    { time: '08:00', total: 320, completed: 260, processing: 45, failed: 15 },
  ];

  const sentimentData = [
    { name: 'Positive', value: 45, fill: 'hsl(var(--chart-1))' },
    { name: 'Neutral', value: 35, fill: 'hsl(var(--chart-2))' },
    { name: 'Negative', value: 20, fill: 'hsl(var(--chart-4))' },
  ];

  const statusDistribution = [
    { status: 'COMPLETED', count: 2540, color: 'bg-green-500/20' },
    { status: 'PROCESSING_AI', count: 145, color: 'bg-blue-500/20' },
    { status: 'IN_PROGRESS', count: 89, color: 'bg-yellow-500/20' },
    { status: 'FAILED', count: 23, color: 'bg-red-500/20' },
    { status: 'ARCHIVED', count: 1832, color: 'bg-gray-500/20' },
  ];

  return (
    <div className="min-h-screen bg-background text-foreground font-mono">
      {/* Terminal Header */}
      <header className="border-b border-border bg-card px-6 py-4 border-green-500/30">
        <div className="flex items-center justify-between">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="text-green-400">$</span>
              <h1 className="text-2xl font-bold text-foreground">voicebot-monitor</h1>
              <span className="text-muted-foreground text-sm">v1.0.0</span>
            </div>
            <p className="text-sm text-green-400/70">{'> Real-time AI voice-bot call monitoring system'}</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2">
              <div className="h-2 w-2 rounded-full bg-green-500 animate-pulse"></div>
              <span className="text-sm text-green-400">LIVE</span>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setAutoRefresh(!autoRefresh)}
              className="text-xs bg-transparent border-green-500/50 text-green-400 hover:bg-green-500/10"
            >
              [{autoRefresh ? 'REFRESH: ON' : 'REFRESH: OFF'}]
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="p-6">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-4 bg-card border border-green-500/30 rounded-none">
            <TabsTrigger value="overview" className="rounded-none data-[state=active]:bg-green-500/20 data-[state=active]:text-green-400">
              [OVERVIEW]
            </TabsTrigger>
            <TabsTrigger value="calls" className="rounded-none data-[state=active]:bg-green-500/20 data-[state=active]:text-green-400">
              [CALLS]
            </TabsTrigger>
            <TabsTrigger value="analytics" className="rounded-none data-[state=active]:bg-green-500/20 data-[state=active]:text-green-400">
              [ANALYTICS]
            </TabsTrigger>
            <TabsTrigger value="status" className="rounded-none data-[state=active]:bg-green-500/20 data-[state=active]:text-green-400">
              [STATUS]
            </TabsTrigger>
          </TabsList>

          {/* Overview Tab */}
          <TabsContent value="overview" className="space-y-6 mt-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <CallMetrics title="TOTAL_CALLS" value="2,629" trend={12} />
              <CallMetrics title="SUCCESS_RATE" value="96.5%" trend={3} />
              <CallMetrics title="AVG_PROCESSING" value="2.3s" trend={-5} />
              <CallMetrics title="AI_FAILURES" value="23" trend={-8} />
            </div>

            <RealTimeStatus statusDistribution={statusDistribution} />

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Call Volume Chart */}
              <Card className="bg-card border-green-500/30 rounded-none">
                <CardHeader>
                  <CardTitle className="text-lg font-mono text-green-400">{'[CALL_VOLUME]'}</CardTitle>
                  <CardDescription className="text-green-400/60">Calls processed over time</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={callMetricsData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1a3a1a" />
                      <XAxis dataKey="time" stroke="#22c55e" />
                      <YAxis stroke="#22c55e" />
                      <Tooltip
                        contentStyle={{ backgroundColor: '#0a0a0a', border: '1px solid #22c55e', borderRadius: 0 }}
                        labelStyle={{ color: '#22c55e' }}
                      />
                      <Legend wrapperStyle={{ color: '#22c55e' }} />
                      <Bar dataKey="total" fill="#22c55e" />
                      <Bar dataKey="completed" fill="#16a34a" />
                      <Bar dataKey="processing" fill="#84cc16" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Sentiment Analysis */}
              <Card className="bg-card border-green-500/30 rounded-none">
                <CardHeader>
                  <CardTitle className="text-lg font-mono text-green-400">{'[SENTIMENT_ANALYSIS]'}</CardTitle>
                  <CardDescription className="text-green-400/60">Call sentiment distribution</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={sentimentData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, value }) => `${name}: ${value}%`}
                        outerRadius={100}
                        fill="#22c55e"
                        dataKey="value"
                      >
                        {sentimentData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.fill} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{ backgroundColor: '#0a0a0a', border: '1px solid #22c55e', borderRadius: 0 }}
                        labelStyle={{ color: '#22c55e' }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Calls Tab */}
          <TabsContent value="calls" className="mt-6">
            <Card className="bg-card border-green-500/30 rounded-none">
              <CardHeader>
                <CardTitle className="text-lg font-mono text-green-400">{'[CALL_HISTORY]'}</CardTitle>
                <CardDescription className="text-green-400/60">Real-time call processing logs</CardDescription>
              </CardHeader>
              <CardContent>
                <CallTable />
              </CardContent>
            </Card>
          </TabsContent>

          {/* Analytics Tab */}
          <TabsContent value="analytics" className="mt-6">
            <Card className="bg-card border-green-500/30 rounded-none">
              <CardHeader>
                <CardTitle className="text-lg font-mono text-green-400">{'[PERFORMANCE_METRICS]'}</CardTitle>
                <CardDescription className="text-green-400/60">System performance analytics</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div>
                    <h3 className="text-green-400 font-mono mb-4">{'> Latency Distribution'}</h3>
                    <ResponsiveContainer width="100%" height={300}>
                      <LineChart data={callMetricsData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1a3a1a" />
                        <XAxis dataKey="time" stroke="#22c55e" />
                        <YAxis stroke="#22c55e" />
                        <Tooltip
                          contentStyle={{ backgroundColor: '#0a0a0a', border: '1px solid #22c55e', borderRadius: 0 }}
                          labelStyle={{ color: '#22c55e' }}
                        />
                        <Legend wrapperStyle={{ color: '#22c55e' }} />
                        <Line type="monotone" dataKey="completed" stroke="#22c55e" strokeWidth={2} />
                        <Line type="monotone" dataKey="processing" stroke="#84cc16" strokeWidth={2} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Status Tab */}
          <TabsContent value="status" className="mt-6">
            <Card className="bg-card border-green-500/30 rounded-none">
              <CardHeader>
                <CardTitle className="text-lg font-mono text-green-400">{'[CALL_STATE_MACHINE]'}</CardTitle>
                <CardDescription className="text-green-400/60">Current system state distribution</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {statusDistribution.map((item, idx) => (
                    <div key={idx} className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="font-mono text-green-400">{`> ${item.status}`}</span>
                        <span className="text-green-400 font-mono">{item.count.toLocaleString()}</span>
                      </div>
                      <div className="w-full bg-green-500/10 border border-green-500/30 h-8 rounded-none flex items-center overflow-hidden">
                        <div
                          className="bg-green-500/50 h-full flex items-center justify-center text-xs font-mono text-green-400"
                          style={{ width: `${(item.count / 5000) * 100}%` }}
                        >
                          {item.count > 50 && `${Math.round((item.count / 5000) * 100)}%`}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>

      {/* Terminal Footer */}
      <footer className="border-t border-green-500/30 bg-card p-4 m-6 rounded-none">
        <p className="text-xs text-green-400/60 font-mono">
          {'$ voicebot-monitor [v1.0.0] | Status: Connected | Backend: http://localhost:8000 | DB: Connected'}
        </p>
      </footer>
    </div>
  );
}
