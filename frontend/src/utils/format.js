/**
 * 格式化工具函数
 */

/**
 * 百分比格式化（如 0.65 → "65%"）
 */
export function formatPercent(value, decimals = 0) {
  if (value == null || isNaN(value)) return '0%'
  return (value * 100).toFixed(decimals) + '%'
}

/**
 * 数字千分位格式化（如 12345 → "12,345"）
 */
export function formatNumber(value) {
  if (value == null) return '0'
  return Number(value).toLocaleString()
}

/**
 * 日期格式化
 */
export function formatDate(dateStr, format = 'YYYY-MM-DD') {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const map = {
    YYYY: d.getFullYear(),
    MM: String(d.getMonth() + 1).padStart(2, '0'),
    DD: String(d.getDate()).padStart(2, '0'),
    HH: String(d.getHours()).padStart(2, '0'),
    mm: String(d.getMinutes()).padStart(2, '0'),
    ss: String(d.getSeconds()).padStart(2, '0'),
  }
  let result = format
  for (const [key, val] of Object.entries(map)) {
    result = result.replace(key, val)
  }
  return result
}

/**
 * 相对时间（如 "3天前"）
 */
export function timeAgo(dateStr) {
  if (!dateStr) return ''
  const now = new Date()
  const d = new Date(dateStr)
  const diff = now - d
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)

  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 30) return `${days}天前`
  if (days < 365) return `${Math.floor(days / 30)}个月前`
  return `${Math.floor(days / 365)}年前`
}

/**
 * 秒数格式化为 mm:ss
 */
export function formatTime(seconds) {
  if (!seconds || seconds < 0) return '00:00'
  const m = Math.floor(seconds / 60)
  const s = Math.floor(seconds % 60)
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

/**
 * VIP到期日期展示
 */
export function formatVipExpire(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const now = new Date()
  if (d > now) {
    return formatDate(dateStr, 'YYYY-MM-DD') + ' 到期'
  }
  return '已过期'
}
