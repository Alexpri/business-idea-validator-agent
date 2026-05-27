<template>
  <div class="brief-panel">
    <div class="brief-header">
      <h2 class="brief-title">One-Page Brief</h2>
      <div class="brief-actions">
        <button class="action-btn" @click="copy">
          {{ copied ? 'Copied!' : 'Copy' }}
        </button>
        <button class="action-btn" @click="download">Download .md</button>
      </div>
    </div>
    <div class="brief-body" v-html="renderedBrief" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { marked } from 'marked'

const props = defineProps<{ brief: string }>()

const copied = ref(false)

const renderedBrief = computed(() => marked.parse(props.brief))

async function copy() {
  await navigator.clipboard.writeText(props.brief)
  copied.value = true
  setTimeout(() => (copied.value = false), 2000)
}

function download() {
  const blob = new Blob([props.brief], { type: 'text/markdown' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'business-brief.md'
  a.click()
  URL.revokeObjectURL(url)
}
</script>

<style scoped>
.brief-panel {
  border: 1.5px solid #22c55e;
  border-radius: 10px;
  padding: 1.5rem;
  background: #fafffe;
}

.brief-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.25rem;
}

.brief-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin: 0;
  color: #111;
}

.brief-actions {
  display: flex;
  gap: 0.5rem;
}

.action-btn {
  padding: 0.4rem 1rem;
  font-size: 0.85rem;
  font-weight: 500;
  border: 1.5px solid #111;
  background: #fff;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}

.action-btn:hover {
  background: #111;
  color: #fff;
}

.brief-body {
  font-size: 0.9rem;
  line-height: 1.7;
  color: #222;
}

.brief-body :deep(h1),
.brief-body :deep(h2),
.brief-body :deep(h3) {
  margin-top: 1.25rem;
  margin-bottom: 0.4rem;
  color: #111;
}

.brief-body :deep(h1) { font-size: 1.2rem; }
.brief-body :deep(h2) { font-size: 1rem; }
.brief-body :deep(h3) { font-size: 0.95rem; }

.brief-body :deep(ul),
.brief-body :deep(ol) {
  padding-left: 1.5rem;
  margin: 0.5rem 0;
}

.brief-body :deep(li) {
  margin-bottom: 0.25rem;
}

.brief-body :deep(p) {
  margin: 0.5rem 0;
}

.brief-body :deep(strong) {
  color: #111;
}

.brief-body :deep(hr) {
  border: none;
  border-top: 1.5px solid #e5e5e5;
  margin: 1rem 0;
}
</style>
