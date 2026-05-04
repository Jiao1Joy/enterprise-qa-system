/**
 * 聊天相关API
 */
import request from './request'

export const chatApi = {
  /**
   * 发起问答
   * @param {string} question - 问题
   * @param {string} sessionId - 会话ID
   */
  query(question, sessionId) {
    return request.post('/chat/query', { question, session_id: sessionId })
  },
  
  /**
   * 获取问答历史
   * @param {object} params - 查询参数
   */
  getHistory(params) {
    return request.get('/chat/history', { params })
  },
  
  /**
   * 获取会话列表
   */
  getSessions() {
    return request.get('/chat/sessions')
  },
  
  /**
   * 评价回答
   * @param {number} historyId - 历史记录ID
   * @param {number} rating - 评分
   */
  rateAnswer(historyId, rating) {
    return request.post('/chat/rating', { history_id: historyId, rating })
  },
  
  /**
   * 删除历史记录
   * @param {number} historyId - 历史记录ID
   */
  deleteHistory(historyId) {
    return request.delete(`/chat/delete/${historyId}`)
  }
}
