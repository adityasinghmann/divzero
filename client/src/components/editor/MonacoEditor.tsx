// Monaco, bundled with the app instead of fetched from a public CDN, so the editor is there
// whenever the site is: on networks that block the CDN, and on days it is slow or down.
// Only ever imported lazily (see CodeEditor), so no other page pays for it.
import Editor, { loader, type EditorProps } from '@monaco-editor/react';
import * as monaco from 'monaco-editor/editor/editor.api';
import 'monaco-editor/features/register.all';
import 'monaco-editor/languages/definitions/cpp/register';
import 'monaco-editor/languages/definitions/java/register';
import 'monaco-editor/languages/definitions/python/register';
import EditorWorker from 'monaco-editor/editor/editor.worker?worker';

self.MonacoEnvironment = { getWorker: () => new EditorWorker() };
loader.config({ monaco });

export default function MonacoEditor(props: EditorProps) {
  return <Editor {...props} />;
}
