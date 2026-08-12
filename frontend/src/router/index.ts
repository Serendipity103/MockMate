import { createRouter, createWebHashHistory } from 'vue-router'
import ChatView from '@/views/ChatView.vue'
import InterviewView from '@/views/InterviewView.vue'
import KnowledgeView from '@/views/KnowledgeView.vue'
import HistoryView from '@/views/HistoryView.vue'
import StatsView from '@/views/StatsView.vue'
import SettingsView from '@/views/SettingsView.vue'
import AboutView from '@/views/AboutView.vue'

const routes = [
  { path: '/', name: 'chat', component: ChatView, meta: { title: '对话', icon: 'chat' } },
  { path: '/interview', name: 'interview', component: InterviewView, meta: { title: '面试', icon: 'interview' } },
  { path: '/knowledge', name: 'knowledge', component: KnowledgeView, meta: { title: '知识库', icon: 'knowledge' } },
  { path: '/history', name: 'history', component: HistoryView, meta: { title: '历史', icon: 'history' } },
  { path: '/stats', name: 'stats', component: StatsView, meta: { title: '成本统计', icon: 'stats' } },
  { path: '/settings', name: 'settings', component: SettingsView, meta: { title: '设置', icon: 'settings' } },
  { path: '/about', name: 'about', component: AboutView, meta: { title: '关于', icon: 'about' } },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

export default router
