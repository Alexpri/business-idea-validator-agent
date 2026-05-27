<template>
  <div class="form-container">
    <h1 class="title">Business Idea Validator</h1>
    <p class="subtitle">Describe your idea. Get a full analyst breakdown in minutes.</p>
    <textarea
      v-model="idea"
      class="textarea"
      placeholder="Describe your business idea. E.g. 'An app that connects freelance chefs with busy families for weekly meal prep.'"
      rows="5"
      @keydown.meta.enter="submit"
      @keydown.ctrl.enter="submit"
    />
    <button
      class="run-btn"
      :disabled="!idea.trim()"
      @click="submit"
    >
      Run Analysis
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const emit = defineEmits<{ submit: [idea: string] }>()

const idea = ref('')

function submit() {
  if (!idea.value.trim()) return
  emit('submit', idea.value.trim())
}
</script>

<style scoped>
.form-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  padding: 2rem;
  gap: 1.5rem;
  max-width: 680px;
  margin: 0 auto;
}

.title {
  font-size: 2rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: #111;
  text-align: center;
  margin: 0;
}

.subtitle {
  color: #666;
  font-size: 1rem;
  text-align: center;
  margin: 0;
}

.textarea {
  width: 100%;
  padding: 1rem 1.25rem;
  font-size: 1rem;
  line-height: 1.6;
  border: 1.5px solid #ddd;
  border-radius: 10px;
  resize: vertical;
  outline: none;
  font-family: inherit;
  transition: border-color 0.15s;
  box-sizing: border-box;
}

.textarea:focus {
  border-color: #111;
}

.run-btn {
  align-self: flex-end;
  padding: 0.75rem 2rem;
  background: #111;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.15s;
}

.run-btn:hover:not(:disabled) {
  opacity: 0.8;
}

.run-btn:disabled {
  opacity: 0.35;
  cursor: not-allowed;
}
</style>
