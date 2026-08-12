<template>
  <div class="knowledge-view">
    <!-- 顶部统计卡片 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-number">{{ store.knowledgeStats.total }}</div>
        <div class="stat-label">总条目</div>
      </div>
      <div class="stat-card" v-for="(count, cat) in store.knowledgeStats.categories" :key="cat">
        <div class="stat-number">{{ count }}</div>
        <div class="stat-label">{{ cat }}</div>
      </div>
    </div>

    <!-- 搜索和筛选 -->
    <div class="toolbar card-wrapper">
      <el-input
        v-model="searchQuery"
        placeholder="搜索知识条目..."
        :prefix-icon="Search"
        clearable
        style="width: 300px"
        @input="doSearch"
      />
      <el-select v-model="filterCategory" placeholder="分类筛选" clearable style="width: 160px">
        <el-option label="全部" value="" />
        <el-option v-for="cat in categories" :key="cat" :label="cat" :value="cat" />
      </el-select>
      <el-select v-model="filterSource" placeholder="来源筛选" clearable style="width: 140px">
        <el-option label="全部" value="" />
        <el-option label="题库" value="题库" />
        <el-option label="知识库" value="知识库" />
        <el-option label="Quill KB" value="Quill KB" />
      </el-select>
      <el-button type="primary" :icon="Refresh" @click="refreshData">
        刷新
      </el-button>
    </div>

    <!-- 知识条目列表 -->
    <div class="list-container card-wrapper">
      <el-table
        :data="filteredItems"
        style="width: 100%"
        height="100%"
        stripe
        @row-click="showDetail"
        highlight-current-row
      >
        <el-table-column prop="title" label="标题" min-width="250">
          <template #default="{ row }">
            <div class="item-title">{{ row.title }}</div>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            <el-tag size="small" v-if="row.category">{{ row.category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="80">
          <template #default="{ row }">
            <el-tag
              size="small"
              :type="row.difficulty === '难' ? 'danger' : row.difficulty === '中' ? 'warning' : 'success'"
            >
              {{ row.difficulty || '中' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="source" label="来源" width="100" />
        <el-table-column label="标签" width="200">
          <template #default="{ row }">
            <el-tag
              v-for="tag in (row.tags || [])"
              :key="tag"
              size="small"
              style="margin-right: 4px"
            >
              {{ tag }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" :title="detailItem?.title" width="700px" top="5vh">
      <div v-if="detailItem" class="detail-content">
        <div class="detail-meta">
          <el-tag>{{ detailItem.category }}</el-tag>
          <el-tag :type="detailItem.difficulty === '难' ? 'danger' : 'warning'">
            {{ detailItem.difficulty }}
          </el-tag>
          <el-tag type="info">{{ detailItem.source }}</el-tag>
          <span class="detail-time">更新：{{ detailItem.updated_at }}</span>
        </div>
        <div class="detail-body" v-html="formatContent(detailItem.content)"></div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import { useAppStore } from '@/stores'
import { callSync } from '@/utils/bridge'

const store = useAppStore()

const searchQuery = ref('')
const filterCategory = ref('')
const filterSource = ref('')
const allItems = ref<any[]>([])
const detailVisible = ref(false)
const detailItem = ref<any>(null)

const categories = computed(() => Object.keys(store.knowledgeStats.categories))

const filteredItems = computed(() => {
  let items = allItems.value
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    items = items.filter(
      (i) =>
        i.title.toLowerCase().includes(q) ||
        (i.tags || []).some((t: string) => t.toLowerCase().includes(q))
    )
  }
  if (filterCategory.value) {
    items = items.filter((i) => i.category === filterCategory.value)
  }
  if (filterSource.value) {
    items = items.filter((i) => i.source === filterSource.value)
  }
  return items
})

async function refreshData() {
  try {
    const items = await callSync('get_knowledge_list')
    allItems.value = Array.isArray(items) ? items : []
  } catch (e) {
    // 开发模式使用模拟数据
    allItems.value = [
      { id: '1', title: 'Python装饰器原理', category: 'Python', difficulty: '中', source: '题库', tags: ['Python', '装饰器'] },
      { id: '2', title: 'RAG检索增强生成', category: 'AI/LLM', difficulty: '中', source: '题库', tags: ['RAG', 'LLM', 'Agent'] },
      { id: '3', title: 'TCP三次握手详解', category: '计算机网络', difficulty: '中', source: '知识库', tags: ['TCP', '网络'] },
      { id: '4', title: '快速排序算法实现', category: '算法', difficulty: '中', source: 'Quill KB', tags: ['算法', '排序'] },
    ]
  }
}

function doSearch() {
  // 搜索由 computed 自动处理
}

async function showDetail(row: any) {
  try {
    const detail = await callSync('get_knowledge_detail', row.id)
    detailItem.value = detail
    detailVisible.value = true
  } catch (e) {
    detailItem.value = row
    detailVisible.value = true
  }
}

function formatContent(text: string) {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br>')
    .replace(/`([^`]+)`/g, '<code style="background:#f0f0f0;padding:2px 6px;border-radius:4px;">$1</code>')
}

onMounted(refreshData)
</script>

<style scoped>
.knowledge-view {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
}

.stats-row {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.stat-card {
  background: var(--card-bg);
  border-radius: 10px;
  padding: 16px 24px;
  min-width: 100px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.stat-number {
  font-size: 28px;
  font-weight: 700;
  color: var(--primary-color);
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.toolbar {
  display: flex;
  gap: 12px;
  align-items: center;
}

.list-container {
  flex: 1;
  overflow: hidden;
}

.item-title {
  font-weight: 500;
  cursor: pointer;
}

.detail-meta {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.detail-time {
  font-size: 12px;
  color: var(--text-secondary);
}

.detail-body {
  line-height: 1.8;
  font-size: 14px;
}
</style>
