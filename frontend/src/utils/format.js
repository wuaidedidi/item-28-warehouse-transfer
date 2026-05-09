import dayjs from 'dayjs'

export const formatDateTime = (value) => {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

export const statusType = (status) => {
  const map = {
    待审批: 'warning',
    已批准: 'success',
    已拒绝: 'danger',
    已完成: 'success',
    待确认: 'warning',
    已确认: 'success',
    待处理: 'danger',
    已解除: 'info',
    待审核: 'warning',
    已登记: 'info'
  }
  return map[status] || 'info'
}
