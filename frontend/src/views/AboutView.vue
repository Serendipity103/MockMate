<template>
  <div class="about-view">
    <div class="about-content card-wrapper">
      <div class="logo-wrapper">
        <div class="logo-icon">IA</div>
      </div>
      <h1 class="app-name">Interview Assistant</h1>
      <p class="version-text">v{{ store.version || '1.0.0' }}</p>

      <!-- GitHub 链接 -->
      <div class="github-area">
        <a class="github-link" @click.prevent="openGitHub" title="在浏览器中打开">
          <svg class="github-icon" viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
            <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
          </svg>
          GitHub
          <svg class="external-arrow" viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M7 17L17 7M7 7h10v10" />
          </svg>
        </a>
      </div>

      <el-button
        class="update-btn"
        :icon="Refresh"
        :loading="checking"
        @click="checkUpdate"
      >
        {{ checking ? '检查中...' : '检查更新' }}
      </el-button>
      <p v-if="updateMsg" class="update-msg">{{ updateMsg }}</p>

      <p class="copyright">© 2024 Interview Assistant. All rights reserved.</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import { useAppStore } from '@/stores'
import { openUrl } from '@/utils/bridge'

const store = useAppStore()
const checking = ref(false)
const updateMsg = ref('')

function openGitHub() {
  openUrl('https://github.com/Serendipity103')
}

async function checkUpdate() {
  checking.value = true
  updateMsg.value = ''

  try {
    const resultStr = await new Promise<string>((resolve) => {
      const backend = (window as any).backendObj
      if (!backend) {
        resolve(JSON.stringify({ error: '后端未连接' }))
        return
      }

      const handler = (result: any) => {
        backend.update_check_result.disconnect(handler)
        resolve(typeof result === 'string' ? result : JSON.stringify(result))
      }
      backend.update_check_result.connect(handler)

      setTimeout(() => {
        backend.update_check_result.disconnect(handler)
        resolve(JSON.stringify({ error: '检查超时，请稍后重试' }))
      }, 10000)

      backend.check_update()
    })

    const data = JSON.parse(resultStr)
    if (data.error) {
      updateMsg.value = data.error
    } else if (data.has_update) {
      updateMsg.value = `发现新版本 v${data.latest}！`
    } else {
      updateMsg.value = '已是最新版本'
    }
  } catch {
    updateMsg.value = '检查更新失败'
  } finally {
    checking.value = false
  }
}
</script>

<style scoped>
.about-view {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.about-content {
  text-align: center;
  padding: 48px 40px;
  max-width: 380px;
  width: 100%;
}

.logo-wrapper {
  margin-bottom: 20px;
}

.logo-icon {
  width: 64px;
  height: 64px;
  border-radius: 16px;
  background: linear-gradient(135deg, #409eff 0%, #6366f1 100%);
  color: #fff;
  font-size: 24px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
}

.app-name {
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 8px;
  color: var(--text-primary);
}

.version-text {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 28px;
}

.github-area {
  margin-bottom: 24px;
}

.github-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: var(--primary-color);
  cursor: pointer;
  text-decoration: none;
  transition: opacity 0.2s;
}

.github-link:hover {
  opacity: 0.78;
  text-decoration: underline;
}

.github-icon {
  flex-shrink: 0;
}

.external-arrow {
  flex-shrink: 0;
  opacity: 0.55;
}

.update-btn {
  margin-bottom: 8px;
}

.update-msg {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 8px 0 0;
}

.copyright {
  margin-top: 32px;
  font-size: 12px;
  color: var(--text-secondary);
  opacity: 0.6;
}
</style>
