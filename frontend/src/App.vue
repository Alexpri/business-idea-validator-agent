<template>
  <div class="app">
    <!-- Landing -->
    <IdeaForm v-if="state.phase === 'idle'" @submit="handleSubmit" />

    <!-- Live feed + brief -->
    <div v-else class="run-layout">
      <header class="run-header">
        <div class="run-header-inner">
          <span class="run-title">Business Idea Validator</span>
          <button class="new-btn" @click="reset">New idea</button>
        </div>
      </header>

      <main class="run-main">
        <div class="idea-pill">{{ submittedIdea }}</div>

        <LiveFeed
          :steps="state.steps"
          :running="state.phase === 'running'"
        />

        <div v-if="state.fatalError" class="fatal-error">
          {{ state.fatalError }}
        </div>

        <BriefPanel v-if="state.phase === 'done' && state.brief" :brief="state.brief" />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import IdeaForm from './components/IdeaForm.vue'
import LiveFeed from './components/LiveFeed.vue'
import BriefPanel from './components/BriefPanel.vue'
import { useValidator } from './composables/useValidator'

const { state, validate, reset } = useValidator()
const submittedIdea = ref('')

async function handleSubmit(idea: string) {
  submittedIdea.value = idea
  await validate(idea)
}
</script>

<style>
*, *::before, *::after { box-sizing: border-box; }

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
  background: #f8f8f8;
  color: #111;
  -webkit-font-smoothing: antialiased;
}

.app {
  min-height: 100vh;
}

.run-layout {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.run-header {
  position: sticky;
  top: 0;
  z-index: 10;
  background: #fff;
  border-bottom: 1px solid #e5e5e5;
  padding: 0.75rem 1.5rem;
}

.run-header-inner {
  max-width: 720px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.run-title {
  font-weight: 700;
  font-size: 0.95rem;
  letter-spacing: -0.01em;
}

.new-btn {
  font-size: 0.85rem;
  padding: 0.3rem 0.85rem;
  border: 1.5px solid #ddd;
  background: #fff;
  border-radius: 6px;
  cursor: pointer;
  transition: border-color 0.15s;
}

.new-btn:hover {
  border-color: #111;
}

.run-main {
  max-width: 720px;
  margin: 0 auto;
  width: 100%;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.idea-pill {
  font-size: 0.9rem;
  color: #555;
  background: #fff;
  border: 1.5px solid #e5e5e5;
  border-radius: 8px;
  padding: 0.6rem 1rem;
  font-style: italic;
}

.fatal-error {
  padding: 1rem;
  background: #fff0f0;
  border: 1.5px solid #ef4444;
  border-radius: 8px;
  color: #ef4444;
  font-size: 0.9rem;
}
</style>
