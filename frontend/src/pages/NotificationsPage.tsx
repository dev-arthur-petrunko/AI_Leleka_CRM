import { useEffect } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { BellRing, CheckCheck } from 'lucide-react';
import { api } from '../api';
import { Badge, Button, Card, EmptyState, ErrorState, Skeleton } from '../components/ui';

type Note = { text: string; kind?: string; ref?: unknown; ts?: number };

function clean(s: string): string {
  // тексти з сервера іноді починаються з емодзі — в інтерфейсі їх не показуємо
  return (s || '').replace(/^[\u2600-\u27BF\u2B00-\u2BFF\uFE0F ]+/, '');
}

function fmtTs(ts?: number): string {
  if (!ts) return '';
  try {
    return new Date(ts * 1000).toLocaleString('uk-UA');
  } catch {
    return '';
  }
}

export default function NotificationsPage() {
  const qc = useQueryClient();
  const { data, error, isLoading, refetch } = useQuery({
    queryKey: ['notifications'],
    queryFn: () => api<Note[]>('/notifications'),
    refetchInterval: 30000,
  });

  // Відкрили екран — усе поточне прочитано; бейдж у шапці гасне.
  useEffect(() => {
    if (!data || data.length === 0) return;
    api('/notifications/read', { method: 'POST' })
      .then(() => qc.invalidateQueries({ queryKey: ['notif-unread'] }))
      .catch(() => {});
  }, [data, qc]);

  async function markRead() {
    await api('/notifications/read', { method: 'POST' }).catch(() => null);
    await refetch();
  }

  if (isLoading) return <Card><Skeleton rows={5} /></Card>;
  if (error || !data) return <Card><ErrorState onRetry={() => refetch()} /></Card>;
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxWidth: 720 }}>
      <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
        <h2 style={{ margin: 0, flex: 1, fontSize: 20 }}>Сповіщення</h2>
        <Button variant="ghost" onClick={markRead} disabled={data.length === 0}>
          <CheckCheck size={16} /> Позначити прочитаними
        </Button>
      </div>
      {data.length === 0 && (
        <Card><EmptyState pose="headset" title="Сповіщень немає" hint="Помилки синхронізації і важливі події зʼявляться тут." /></Card>
      )}
      {data.map((n, i) => (
        <Card key={i} style={{ padding: 12, display: 'flex', gap: 10, alignItems: 'flex-start' }}>
          <BellRing size={18} aria-hidden style={{ color: 'var(--warning)', flex: 'none', marginTop: 2 }} />
          <div style={{ minWidth: 0, flex: 1 }}>
            <div>{clean(n.text)}</div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>
              {[n.kind, fmtTs(n.ts)].filter(Boolean).join(' · ')}
            </div>
          </div>
          {n.kind && <Badge tone={n.kind.includes('error') || n.kind.includes('stale') ? 'bad' : 'info'}>{n.kind}</Badge>}
        </Card>
      ))}
    </div>
  );
}
