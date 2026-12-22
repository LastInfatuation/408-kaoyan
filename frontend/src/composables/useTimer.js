/**
 * 答题计时器 composable
 */
import { ref, onUnmounted } from 'vue'

export function useTimer() {
  const seconds = ref(0)
  let interval = null

  function start() {
    if (interval) return
    interval = setInterval(() => {
      seconds.value++
    }, 1000)
  }

  function stop() {
    if (interval) {
      clearInterval(interval)
      interval = null
    }
  }

  function reset() {
    stop()
    seconds.value = 0
  }

  onUnmounted(() => {
    stop()
  })

  return {
    seconds,
    start,
    stop,
    reset,
  }
}
