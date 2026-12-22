/**
 * 分页逻辑 composable
 */
import { ref, computed } from 'vue'

export function usePagination(fetchFn, defaultPageSize = 20) {
  const list = ref([])
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(defaultPageSize)
  const loading = ref(false)

  const totalPages = computed(() => Math.ceil(total.value / pageSize.value))
  const hasMore = computed(() => page.value < totalPages.value)
  const isEmpty = computed(() => total.value === 0 && !loading.value)

  async function fetch(params = {}) {
    loading.value = true
    try {
      const res = await fetchFn({
        ...params,
        page: page.value,
        page_size: pageSize.value,
      })
      if (res.results) {
        // 后端分页格式
        list.value = res.results
        total.value = res.total || res.count || 0
      } else if (Array.isArray(res)) {
        list.value = res
        total.value = res.length
      }
      return res
    } finally {
      loading.value = false
    }
  }

  function changePage(newPage) {
    page.value = newPage
  }

  function reset() {
    page.value = 1
    list.value = []
    total.value = 0
  }

  return {
    list,
    total,
    page,
    pageSize,
    totalPages,
    hasMore,
    isEmpty,
    loading,
    fetch,
    changePage,
    reset,
  }
}
