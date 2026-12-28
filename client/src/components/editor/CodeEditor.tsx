import { Component, lazy, Suspense, useEffect, useState, type ReactNode } from 'react';
import type { EditorProps } from '@monaco-editor/react';

const MonacoEditor = lazy(() => import('./MonacoEditor'));

/** How long a slow connection gets before the page admits something may be wrong. */
const SLOW_MS = 15_000;

function Notice({ children }: { children: ReactNode }) {
  return (
    <div role="status" className="h-full flex flex-col items-center justify-center gap-4 px-6 text-center font-mono text-xs text-white/60">
      {children}
    </div>
  );
}

function ReloadButton() {
  return (
    <button
      onClick={() => window.location.reload()}
      className="border border-white/40 px-4 py-1.5 text-white hover:bg-white hover:text-black transition-colors cursor-pointer"
    >
      RELOAD PAGE
    </button>
  );
}

function Loading() {
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    const timer = setTimeout(() => setSlow(true), SLOW_MS);
    return () => clearTimeout(timer);
  }, []);
  return (
    <Notice>
      {slow ? 'THE EDITOR IS TAKING LONGER THAN USUAL TO LOAD.' : 'LOADING EDITOR...'}
      {slow && <ReloadButton />}
    </Notice>
  );
}

/** A failed download (offline, or a new version was deployed while this page was open). */
class LoadBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <Notice>
        THE CODE EDITOR COULD NOT BE LOADED. CHECK YOUR CONNECTION.
        <ReloadButton />
      </Notice>
    );
  }
}

export default function CodeEditor(props: EditorProps) {
  return (
    <LoadBoundary>
      <Suspense fallback={<Loading />}>
        <MonacoEditor {...props} loading={<Loading />} />
      </Suspense>
    </LoadBoundary>
  );
}
