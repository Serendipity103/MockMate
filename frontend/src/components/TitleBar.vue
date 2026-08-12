<template>
  <div
    class="titlebar"
    @mousedown.left="onTitleMouseDown"
    @dblclick="onTitleDblClick"
  >
    <div class="titlebar-left">
      <span class="app-name">AI 面试助手</span>
    </div>
    <div class="titlebar-right">
      <button
        class="win-btn win-btn-min"
        title="最小化"
        @mousedown.stop
        @click="minimize"
      >
        <svg width="10" height="1" viewBox="0 0 10 1">
          <rect width="10" height="1" fill="currentColor" />
        </svg>
      </button>
      <button
        class="win-btn win-btn-max"
        title="最大化"
        @mousedown.stop
        @click="maximize"
      >
        <svg width="10" height="10" viewBox="0 0 10 10">
          <rect x="0" y="0" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1" />
        </svg>
      </button>
      <button
        class="win-btn win-btn-close"
        title="关闭"
        @mousedown.stop
        @click="closeWin"
      >
        <svg width="10" height="10" viewBox="0 0 10 10">
          <line x1="1" y1="1" x2="9" y2="9" stroke="currentColor" stroke-width="1.2" />
          <line x1="9" y1="1" x2="1" y2="9" stroke="currentColor" stroke-width="1.2" />
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAppStore } from '@/stores'

const store = useAppStore()

function onTitleMouseDown() {
  store.startWindowDrag()
}

function onTitleDblClick() {
  store.maximizeWindow()
}

function minimize() {
  store.minimizeWindow()
}

function maximize() {
  store.maximizeWindow()
}

function closeWin() {
  // 触发全局 Element Plus 风格退出确认弹窗，弹窗在 App.vue 中定义
  store.showExitConfirm()
}
</script>

<style scoped>
.titlebar {
  height: 40px;
  min-height: 40px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 0 0 16px;
  background: var(--sidebar-bg);
  border-bottom: 1px solid var(--border-color);
  user-select: none;
  cursor: default;
}

.titlebar-left {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.app-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  opacity: 0.85;
}

.titlebar-right {
  display: flex;
  align-items: stretch;
  height: 100%;
}

.win-btn {
  width: 46px;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  transition: background 0.15s;
}

.win-btn:hover {
  background: rgba(255, 255, 255, 0.08);
  color: var(--text-primary);
}

.win-btn-close:hover {
  background: #e81123;
  color: #fff;
}
</style>
