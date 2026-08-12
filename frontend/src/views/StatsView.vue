<template>
  <div class="stats-view">
    <!-- 加载中 -->
    <div v-if="loading" class="status-area">
      <el-icon class="loading-icon"><Loading /></el-icon>
      <span>正在加载成本统计...</span>
    </div>

    <!-- 加载失败 -->
    <div v-else-if="loadError" class="status-area error">
      <p>{{ loadError }}</p>
      <el-button @click="loadStats" size="small" type="primary">重试</el-button>
    </div>

    <!-- 空数据 -->
    <div v-else-if="isEmpty" class="status-area">
      <el-icon class="empty-icon"><DataAnalysis /></el-icon>
      <p>暂无使用记录</p>
      <p class="hint">开始使用对话或面试功能后，这里会显示成本统计</p>
    </div>

    <!-- 正常显示 -->
    <template v-else>
      <div class="stats-cards">
        <div class="stat-card card-wrapper">
          <div class="stat-label">今日调用</div>
          <div class="stat-value">{{ todayStats.total_calls }}</div>
        </div>
        <div class="stat-card card-wrapper">
          <div class="stat-label">今日 Token</div>
          <div class="stat-value">{{ todayStats.total_tokens.toLocaleString() }}</div>
        </div>
        <div class="stat-card card-wrapper">
          <div class="stat-label">今日费用</div>
          <div class="stat-value">¥{{ todayStats.total_cost.toFixed(6) }}</div>
        </div>
      </div>

      <div class="stats-section card-wrapper">
        <h3>近期消耗趋势</h3>
        <div class="section-placeholder">趋势图表将在后续版本中提供</div>
      </div>

      <div class="stats-section card-wrapper">
        <h3>历史统计</h3>
        <div class="history-table">
          <div class="history-row history-header">
            <span>时间段</span>
            <span>调用次数</span>
            <span>Token 消耗</span>
            <span>费用</span>
          </div>
          <div class="history-row" v-for="item in historyItems" :key="item.label">
            <span>{{ item.label }}</span>
            <span>{{ item.total_calls }}</span>
            <span>{{ item.total_tokens.toLocaleString() }}</span>
            <span>¥{{ item.total_cost.toFixed(6) }}</span>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Loading, DataAnalysis } from '@element-plus/icons-vue'

const todayStats = ref({ total_calls: 0, total_tokens: 0, total_cost: 0 })
const weekStats = ref({ total_calls: 0, total_tokens: 0, total_cost: 0 })
const allStats = ref({ total_calls: 0, total_tokens: 0, total_cost: 0 })

const loading = ref(true)
const loadError = ref('')
const isEmpty = ref(false)

onMounted(() => {
  loadStats()
})

function loadStats() {
  loading.value = true
  loadError.value = ''

  const tryFetch = () => {
    const backend = (window as any).backendObj
    if (!backend || !backend.get_cost_stats) {
      return false
    }

    // QWebChannel: @pyqtSlot(result=str) 是回调模式
    backend.get_cost_stats((raw: any) => {
      loading.value = false
      try {
        const str = typeof raw === 'string' ? raw : JSON.stringify(raw)
        const data = JSON.parse(str)
        Object.assign(todayStats.value, data.today || {})
        Object.assign(weekStats.value, data.week || {})
        Object.assign(allStats.value, data.all || {})

        // 判断是否为空
        const total =
          (allStats.value.total_calls || 0) +
          (allStats.value.total_tokens || 0) +
          (allStats.value.total_cost || 0)
        isEmpty.value = total === 0
      } catch (e) {
        console.error('解析成本统计失败:', e)
        loadError.value = '解析数据失败，请重试'
      }
    })
    return true
  }

  // 立即尝试一次
  if (tryFetch()) return

  // 后端尚未就绪，轮询等待（最多 5 秒）
  let attempts = 0
  const interval = setInterval(() => {
    attempts++
    if (tryFetch()) {
      clearInterval(interval)
    } else if (attempts > 16) {
      clearInterval(interval)
      loading.value = false
      loadError.value = '后端未就绪，请稍后重试'
    }
  }, 300)
}

const historyItems = computed(() => [
  { label: '今日', ...todayStats.value },
  { label: '本周', ...weekStats.value },
  { label: '全部', ...allStats.value },
])
</script>

<style scoped>
.stats-view {
  height: 100%;
  overflow-y: auto;
  padding: 24px;
}

.status-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  color: var(--text-secondary);
  gap: 12px;
}

.status-area.error {
  color: var(--danger-color);
}

.status-area p {
  margin: 0;
  font-size: 14px;
}

.status-area .hint {
  font-size: 12px;
  opacity: 0.7;
}

.loading-icon {
  font-size: 28px;
  animation: rotate 1.2s linear infinite;
}

.empty-icon {
  font-size: 48px;
  opacity: 0.4;
}

@keyframes rotate {
  to {
    transform: rotate(360deg);
  }
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  text-align: center;
  padding: 24px 16px;
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  font-variant-numeric: tabular-nums;
}

.stats-section {
  padding: 20px;
  margin-bottom: 20px;
}

.stats-section h3 {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
}

.section-placeholder {
  padding: 40px 0;
  text-align: center;
  color: var(--text-secondary);
  font-size: 14px;
}

.history-table {
  display: flex;
  flex-direction: column;
}

.history-row {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr 1fr;
  padding: 10px 0;
  border-bottom: 1px solid var(--border-color);
  font-size: 14px;
}

.history-row:last-child {
  border-bottom: none;
}

.history-header {
  font-weight: 600;
  color: var(--text-secondary);
  font-size: 13px;
  border-bottom-width: 0;
}
</style>