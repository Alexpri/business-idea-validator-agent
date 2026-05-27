import { reactive } from 'vue'

export interface Step {
  name: string
  display: string
  description: string
  status: 'running' | 'done' | 'error'
  streamText: string
  result: Record<string, unknown> | null
  errorMessage: string
}

interface ValidatorState {
  phase: 'idle' | 'running' | 'done' | 'error'
  steps: Step[]
  brief: string
  fatalError: string
}

export function useValidator() {
  const state = reactive<ValidatorState>({
    phase: 'idle',
    steps: [],
    brief: '',
    fatalError: '',
  })

  function currentStep(): Step | undefined {
    return [...state.steps].reverse().find(s => s.status === 'running')
  }

  async function validate(idea: string) {
    state.phase = 'running'
    state.steps = []
    state.brief = ''
    state.fatalError = ''

    let response: Response
    try {
      response = await fetch('/api/validate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ idea }),
      })
    } catch (err) {
      state.fatalError = String(err)
      state.phase = 'error'
      return
    }

    if (!response.body) {
      state.fatalError = 'No response body'
      state.phase = 'error'
      return
    }

    const reader = response.body
      .pipeThrough(new TextDecoderStream())
      .getReader()

    let buffer = ''

    while (true) {
      const { value, done } = await reader.read()
      if (done) break

      buffer += value
      const lines = buffer.split('\n')
      buffer = lines.pop() ?? ''

      for (const line of lines) {
        if (!line.startsWith('data:')) continue
        const raw = line.slice(5).trim()
        if (!raw) continue

        let event: Record<string, unknown>
        try {
          event = JSON.parse(raw)
        } catch {
          continue
        }

        handleEvent(event)
      }
    }
  }

  function handleEvent(event: Record<string, unknown>) {
    const type = event.type as string

    if (type === 'step_start') {
      state.steps.push({
        name: event.step as string,
        display: event.display as string,
        description: event.description as string,
        status: 'running',
        streamText: '',
        result: null,
        errorMessage: '',
      })
      return
    }

    if (type === 'token') {
      const step = currentStep()
      if (step) {
        step.streamText += event.text as string
      }
      return
    }

    if (type === 'step_done') {
      const step = state.steps.findLast(s => s.name === (event.step as string) && s.status === 'running')
      if (step) {
        step.status = 'done'
        step.result = event.result as Record<string, unknown>
      }
      return
    }

    if (type === 'pipeline_done') {
      state.brief = event.brief as string
      state.phase = 'done'
      return
    }

    if (type === 'error') {
      const stepName = event.step as string
      const message = event.message as string
      const step = state.steps.findLast(s => s.name === stepName && s.status === 'running')
      if (step) {
        step.status = 'error'
        step.errorMessage = message
      } else {
        state.fatalError = message
      }
      state.phase = 'error'
    }
  }

  function reset() {
    state.phase = 'idle'
    state.steps = []
    state.brief = ''
    state.fatalError = ''
  }

  return { state, validate, reset }
}
