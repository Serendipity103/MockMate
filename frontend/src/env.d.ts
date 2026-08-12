/// <reference types="vite/client" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}

// QWebChannel 全局声明
declare global {
  interface Window {
    backend: BackendBridge
    QWebChannel: any
    qt: any
  }
}

interface QWebChannelTransport {
  send: (data: string) => void
  onmessage: (callback: (msg: any) => void) => void
}

interface BackendBridge {
  // 配置
  get_config(callback: (result: string) => void): void
  get_version(callback: (result: string) => void): void
  update_config(updates_json: string): void
  check_update(): void

  // 知识库
  get_knowledge_stats(callback: (result: string) => void): void
  get_knowledge_list(callback: (result: string) => void): void
  get_knowledge_detail(item_id: string, callback: (result: string) => void): void
  search_knowledge(query: string, callback: (result: string) => void): void

  // RAG 问答
  rag_query(query: string): void

  // 成本统计
  get_cost_stats(callback: (result: string) => void): void

  // 面试
  start_interview(config_json: string): void
  submit_answer(answer: string): void
  save_midway(): void
  archive_interview(result_json: string): void
  get_interview_history(callback: (result: string) => void): void
  get_directions(callback: (result: string) => void): void

  // 信号连接
  rag_result: Signal<string>
  rag_error: Signal<string>
  interview_progress: Signal<string, string>
  interview_error: Signal<string>
  index_progress: Signal<string, number>
  update_check_result: Signal<string>
}

interface Signal<T> {
  connect(callback: (data: T) => void): void
  disconnect(): void
}

interface Signal2<T1, T2> {
  connect(callback: (data1: T1, data2: T2) => void): void
  disconnect(): void
}
