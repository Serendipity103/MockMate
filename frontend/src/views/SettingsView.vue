<template>
  <div class="settings-view">
    <div class="page-header">
      <h2>
        <el-icon><Setting /></el-icon>
        设置
      </h2>
    </div>

    <div class="settings-content">
      <!-- 知识库设置 -->
      <div class="card-wrapper settings-section">
        <h3>知识库设置</h3>
        <el-form label-width="140px" label-position="left">
          <el-form-item label="知识库路径">
            <el-input
              v-model="settings.knowledge_base_path"
              placeholder="D:\Obsidian Vault\Knowledge Base"
            />
          </el-form-item>
          <el-form-item label="面试结果路径">
            <div class="path-row">
              <el-input
                v-model="settings.interviews_path"
                placeholder="留空则使用默认：软件同目录下 data/interviews"
              />
              <el-button @click="onPickDirectory">选择…</el-button>
            </div>
            <span class="form-hint">
              面试完成后 Markdown 记录会保存到此目录。留空时使用软件自带的默认目录。
            </span>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSection('knowledge')">保存路径设置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- AI 模型设置 -->
      <div class="card-wrapper settings-section">
        <h3>AI 模型设置</h3>
        <el-form label-width="140px" label-position="left">
          <el-form-item label="供应商名称">
            <el-input v-model="settings.provider_name" placeholder="DeepSeek" />
          </el-form-item>
          <el-form-item label="API Key">
            <el-input
              v-model="settings.api_key"
              type="password"
              show-password
              placeholder="sk-..."
            />
          </el-form-item>
          <el-form-item label="Base URL">
            <el-input
              v-model="settings.base_url"
              placeholder="https://api.deepseek.com"
            />
          </el-form-item>
          <el-form-item label="模型">
            <el-select v-model="settings.model" style="width: 200px">
              <el-option label="deepseek-chat" value="deepseek-chat" />
              <el-option label="deepseek-reasoner" value="deepseek-reasoner" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSection('ai')">保存 AI 设置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- RAG 设置 -->
      <div class="card-wrapper settings-section">
        <h3>RAG 检索设置</h3>
        <el-form label-width="140px" label-position="left">
          <el-form-item label="检索模式">
            <el-radio-group v-model="settings.rag_mode">
              <el-radio value="tfidf">TF-IDF（默认，零成本）</el-radio>
              <el-radio value="embedding">外部 Embedding API</el-radio>
            </el-radio-group>
          </el-form-item>

          <template v-if="settings.rag_mode === 'embedding'">
            <el-form-item label="Embedding API URL">
              <el-input v-model="settings.embedding_url" placeholder="https://api.deepseek.com/v1/embeddings" />
            </el-form-item>
            <el-form-item label="Embedding API Key">
              <el-input v-model="settings.embedding_key" type="password" show-password placeholder="API Key" />
            </el-form-item>
            <el-form-item label="Embedding 模型">
              <el-input v-model="settings.embedding_model" placeholder="text-embedding-ada-002" />
            </el-form-item>
          </template>

          <el-form-item label="Top-K 值">
            <el-input-number v-model="settings.top_k" :min="1" :max="20" />
            <span class="form-hint">检索结果数量</span>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSection('rag')">保存 RAG 设置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 面试设置 -->
      <div class="card-wrapper settings-section">
        <h3>面试设置</h3>
        <el-form label-width="140px" label-position="left">
          <el-form-item label="追问最大次数">
            <el-input-number v-model="settings.max_follow_ups" :min="0" :max="10" />
            <span class="form-hint">每题最大追问次数</span>
          </el-form-item>
          <el-form-item label="上下文窗口轮数">
            <el-input-number v-model="settings.context_window" :min="1" :max="10" />
            <span class="form-hint">对话滑动窗口轮数</span>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSection('interview')">保存面试设置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 外观设置 -->
      <div class="card-wrapper settings-section">
        <h3>外观设置</h3>
        <el-form label-width="140px" label-position="left">
          <el-form-item label="主题">
            <el-radio-group v-model="settings.theme">
              <el-radio-button value="light">亮色</el-radio-button>
              <el-radio-button value="dark">暗色</el-radio-button>
              <el-radio-button value="system">跟随系统</el-radio-button>
            </el-radio-group>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSection('appearance')">保存外观设置</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { Setting } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useAppStore } from '@/stores'
import { updateConfig, selectDirectory, openPath } from '@/utils/bridge'

const store = useAppStore()

const settings = reactive({
  knowledge_base_path: '',
  interviews_path: '',
  provider_name: 'DeepSeek',
  api_key: '',
  base_url: 'https://api.deepseek.com',
  model: 'deepseek-chat',
  rag_mode: 'tfidf',
  embedding_url: '',
  embedding_key: '',
  embedding_model: '',
  top_k: 5,
  max_follow_ups: 2,
  context_window: 3,
  theme: 'light',
})

onMounted(() => {
  // 从 store 加载当前配置
  if (store.config) {
    settings.knowledge_base_path = store.config.knowledge_base_path || 'D:\\Obsidian Vault\\Knowledge Base'
    settings.interviews_path = store.config.interviews_path || 'D:\\Obsidian Vault\\Interviews'
    settings.rag_mode = store.config.rag_mode || 'tfidf'
    settings.top_k = store.config.top_k || 5
    settings.max_follow_ups = store.config.max_follow_ups || 2
    settings.context_window = store.config.context_window || 3
    settings.theme = store.config.theme || 'light'

    const provider = (store.config.providers || [{}])[0]
    settings.api_key = provider.api_key || ''
    settings.base_url = provider.base_url || 'https://api.deepseek.com'
    settings.model = provider.model || 'deepseek-chat'
  }
})

async function onPickDirectory() {
  const result = await selectDirectory(settings.interviews_path || '')
  if (result.cancelled) return
  if (!result.ok || !result.path) {
    ElMessage.error(result.error || '选择目录失败')
    return
  }
  settings.interviews_path = result.path
  ElMessage.success(`已选择目录：${result.path}`)
  // 顺手写入配置（与下方"保存路径设置"按钮行为一致）
  updateConfig({ interviews_path: result.path })
}

function saveSection(section: string) {
  switch (section) {
    case 'knowledge':
      updateConfig({
        knowledge_base_path: settings.knowledge_base_path,
        interviews_path: settings.interviews_path,
      })
      ElMessage.success('路径设置已保存')
      break
    case 'ai':
      updateConfig({
        providers: [{
          id: 'default',
          name: settings.provider_name,
          api_key: settings.api_key,
          base_url: settings.base_url,
          model: settings.model,
          enabled: true,
        }],
      })
      break
    case 'rag':
      updateConfig({
        rag_mode: settings.rag_mode,
        embedding_api: {
          url: settings.embedding_url,
          api_key: settings.embedding_key,
          model: settings.embedding_model,
        },
        top_k: settings.top_k,
      })
      break
    case 'interview':
      updateConfig({
        max_follow_ups: settings.max_follow_ups,
        context_window: settings.context_window,
      })
      break
    case 'appearance':
      updateConfig({ theme: settings.theme })
      document.documentElement.setAttribute('data-theme', settings.theme)
      break
  }
  ElMessage.success(`${section} 设置已保存`)
}
</script>

<style scoped>
.settings-view {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 16px;
}

.page-header {
  margin-bottom: 16px;
}

.page-header h2 {
  display: flex;
  align-items: center;
  gap: 8px;
}

.settings-content {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-right: 4px;
}

.settings-section h3 {
  font-size: 16px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border-color);
}

.path-row {
  display: flex;
  gap: 8px;
  align-items: center;
  width: 100%;
}

.path-row .el-input {
  flex: 1;
}

.form-hint {
  display: inline-block;
  margin-top: 4px;
  margin-left: 0;
  color: var(--text-secondary);
  font-size: 13px;
}
</style>
